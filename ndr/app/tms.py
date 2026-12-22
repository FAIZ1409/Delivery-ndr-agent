"""TMS client. Every assumption about the sandbox API lives in this file:
ENDPOINTS, normalize(), _body() and applied(). Check them against the sandbox docs."""
import hashlib
import json
import random
import threading
import time
from collections import deque

import httpx

from . import config, db
from .pii import get_logger

log = get_logger("tms")

ENDPOINTS = {
    "shipment": ("GET", "/v1/shipments/{awb}"),
    "ndr_events": ("GET", "/v1/ndr-events"),
    "reschedule": ("POST", "/v1/shipments/{awb}/reattempt"),
    "address": ("POST", "/v1/shipments/{awb}/address"),
    "landmark": ("POST", "/v1/shipments/{awb}/address"),
    "prepaid": ("POST", "/v1/shipments/{awb}/payment-mode"),
    "rto": ("POST", "/v1/shipments/{awb}/rto"),
}


class TMSError(Exception):
    pass


class RateLimiter:
    """Sliding window: at most `rpm` calls in any 60s, per API key."""

    def __init__(self, rpm, window=60.0):
        self.rpm, self.window = rpm, window
        self.calls, self.lock = {}, threading.Lock()

    def acquire(self, key):
        while True:
            with self.lock:
                q = self.calls.setdefault(key, deque())
                now = time.monotonic()
                while q and now - q[0] >= self.window:
                    q.popleft()
                if len(q) < self.rpm:
                    q.append(now)
                    return
                wait = self.window - (now - q[0])
            time.sleep(wait)


limiter = RateLimiter(config.TMS_RPM)


def _first(d, *names, default=None):
    for n in names:
        if d.get(n) not in (None, ""):
            return d[n]
    return default


def normalize(raw: dict) -> dict:
    s = raw.get("data") or raw.get("shipment") or raw
    c = _first(s, "consignee", "customer", default={})
    addr = _first(c, "address", default=None) or _first(s, "address", "delivery_address", default="")
    pin = _first(c, "pincode") or _first(s, "pincode", "pin_code")
    if isinstance(addr, dict):
        pin = pin or addr.get("pincode")
        addr_text, landmark = _first(addr, "line1", "line", "full", default=""), addr.get("landmark")
    else:
        addr_text, landmark = addr, _first(s, "landmark")
    ndr = _first(s, "ndr", default={})
    return {
        "awb": _first(s, "awb", "awb_number"),
        "brand": _first(s, "brand", "brand_name", "seller", default=""),
        "status": str(_first(s, "status", default="")).lower(),
        "reason": str(_first(ndr, "reason", "reason_code") or _first(s, "ndr_reason", "failure_reason", default="")),
        "attempt": _first(s, "attempt_count", "attempts", default=1),
        "name": _first(c, "name", default=""),
        "phone": str(_first(c, "phone", "mobile", default="")),
        "lang": _first(c, "language", "preferred_language"),
        "address": addr_text,
        "landmark": landmark,
        "pincode": str(pin or ""),
        "payment_mode": str(_first(s, "payment_mode", "payment_type", default="")).lower(),
        "amount": _first(s, "cod_amount", "amount"),
        "reattempt_date": _first(s, "reattempt_date", "scheduled_date"),
        "reattempt_slot": _first(s, "reattempt_slot", "slot"),
    }


def _body(action, p):
    if action == "reschedule":
        return {"date": p["date"], "slot": p["slot"]}
    if action == "address":
        return {k: p[k] for k in ("address", "pincode", "landmark") if p.get(k)}
    if action == "landmark":
        return {"landmark": p["landmark"]}
    if action == "prepaid":
        return {"payment_mode": "prepaid"}
    return {"reason": p.get("reason", "customer_refused")}


def applied(s: dict, action: str, p: dict) -> bool:
    if action == "reschedule":
        return s["reattempt_date"] == p["date"] and s["reattempt_slot"] in (p["slot"], None)
    if action == "address":
        return s["pincode"] == p["pincode"] and s["address"] == p["address"]
    if action == "landmark":
        return s["landmark"] == p["landmark"]
    if action == "prepaid":
        return s["payment_mode"] == "prepaid"
    return s["status"].startswith("rto")


class TMSClient:
    def __init__(self, api_key="", base_url=None, http=None, max_tries=5, backoff=0.5):
        self.key = api_key or config.TMS_API_KEY
        self.http = http or httpx.Client(base_url=base_url or config.TMS_BASE_URL, timeout=10)
        self.max_tries, self.backoff = max_tries, backoff

    def _send(self, method, path, **kw):
        limiter.acquire(self.key)
        headers = {"X-API-Key": self.key, "Authorization": f"Bearer {self.key}", **kw.pop("headers", {})}
        return self.http.request(method, path, headers=headers, **kw)

    def _sleep(self, attempt, resp=None):
        retry_after = resp.headers.get("Retry-After") if resp is not None else None
        try:
            delay = float(retry_after)
        except (TypeError, ValueError):
            delay = self.backoff * 2 ** attempt + random.uniform(0, self.backoff)
        time.sleep(min(delay, 60))

    def get(self, path, **params):
        for attempt in range(self.max_tries):
            resp = None
            try:
                resp = self._send("GET", path, params=params)
                if resp.status_code < 400:
                    return resp.json()
                if resp.status_code != 429 and resp.status_code < 500:
                    raise TMSError(f"GET {path} -> {resp.status_code}")
            except httpx.TransportError as e:
                log.warning("GET %s transport error %s", path, type(e).__name__)
            self._sleep(attempt, resp)
        raise TMSError(f"GET {path} failed after {self.max_tries} tries")

    def shipment(self, awb):
        return normalize(self.get(ENDPOINTS["shipment"][1].format(awb=awb)))

    def ndr_events(self, limit=100):
        """Yields every event, following cursor or page-number pagination."""
        params = {"limit": limit}
        while True:
            body = self.get(ENDPOINTS["ndr_events"][1], **params)
            items = body.get("data") or body.get("items") or body.get("events") or []
            yield from items
            cursor = body.get("next_cursor")
            page = body.get("next_page")
            if not page and body.get("has_more") and not cursor:
                page = body.get("page", params.get("page", 1)) + 1
            if cursor:
                params["cursor"] = cursor
            elif page:
                params["page"] = page
            else:
                return

    def write(self, awb, action, payload, ref):
        """Idempotent write. `ref` identifies the NDR attempt. A lost response is
        resolved by reading the shipment before any resend."""
        key = hashlib.sha256(json.dumps([self.key, awb, action, payload, ref], sort_keys=True).encode()).hexdigest()
        row = db.one("SELECT status FROM outbox WHERE key=?", key)
        if row and row["status"] == "done":
            return "duplicate"
        db.run("INSERT OR IGNORE INTO outbox VALUES(?,?,?,?,?,?)",
               key, awb, action, json.dumps(payload, ensure_ascii=False), "pending", time.time())
        method, path = ENDPOINTS[action]
        unknown = bool(row)  # an earlier try may have landed
        for attempt in range(self.max_tries):
            if unknown:
                if applied(self.shipment(awb), action, payload):
                    return self._done(key, "verified")
                unknown = False
            resp = None
            try:
                resp = self._send(method, path.format(awb=awb), json=_body(action, payload),
                                  headers={"Idempotency-Key": key})
                if resp.status_code < 400:
                    return self._done(key, "written")
                if resp.status_code == 409 and applied(self.shipment(awb), action, payload):
                    return self._done(key, "verified")
                if resp.status_code != 429 and resp.status_code < 500:
                    db.run("UPDATE outbox SET status='rejected' WHERE key=?", key)
                    raise TMSError(f"{action} rejected: {resp.status_code}")
                unknown = resp.status_code >= 500
            except httpx.TransportError:
                unknown = True
            log.warning("%s attempt %s failed for %s", action, attempt + 1, awb)
            self._sleep(attempt, resp)
        if unknown and applied(self.shipment(awb), action, payload):
            return self._done(key, "verified")
        raise TMSError(f"{action} failed after {self.max_tries} tries")

    def _done(self, key, how):
        db.run("UPDATE outbox SET status='done' WHERE key=?", key)
        return how
