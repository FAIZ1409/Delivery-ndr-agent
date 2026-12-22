import hashlib
import threading
import time
import uuid

from . import agent, config, db
from .pii import get_logger
from .templates import render
from .tms import TMSClient, TMSError

log = get_logger("service")
_locks = {}
_guard = threading.Lock()
LANGS = {"en", "hi", "ta", "hinglish"}


def lock_for(key):
    with _guard:
        return _locks.setdefault(key, threading.Lock())


def client(api_key):
    return TMSClient(api_key)


def phone_hash(phone):
    return hashlib.sha256(phone[-10:].encode()).hexdigest()


def start(awb, api_key=""):
    """Returns (conversation_id, [texts]). Reuses a live conversation for the same shipment."""
    key = api_key or config.TMS_API_KEY
    with lock_for((key, awb)):
        live = db.one("SELECT id FROM conversations WHERE awb=? AND api_key=? AND status IN ('open','human')", awb, key)
        if live:
            first = db.one("SELECT text FROM messages WHERE conversation_id=? ORDER BY id LIMIT 1", live["id"])
            return live["id"], [first["text"]] if first else []
        s = client(key).shipment(awb)
        if s["phone"] and db.one("SELECT 1 AS x FROM optout WHERE phone_hash=?", phone_hash(s["phone"])):
            db.event(awb, "skipped_opted_out")
            cid, status, texts = uuid.uuid4().hex, "opted_out", []
        else:
            cid, status, texts = uuid.uuid4().hex, "open", None
        lang = s["lang"] if s["lang"] in LANGS else "en"
        now = time.time()
        db.run("INSERT INTO conversations(id,awb,brand,reason,lang,state,status,outcome,data,api_key,created,updated)"
               " VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
               cid, awb, s["brand"], agent.reason_key(s["reason"]), lang,
               "closed" if status == "opted_out" else "open", status, None, "{}", key, now, now)
        if texts is None:
            db.event(awb, "ndr_received", reason=s["reason"], attempt=s["attempt"])
            text = render(f"open_{agent.reason_key(s['reason'])}", lang, awb=awb,
                          name=(s["name"] or "").split(" ")[0],
                          brand=config.brand_config(s["brand"])["display_name"])
            db.message(cid, "agent", text)
            db.event(awb, "contacted", conversation=cid, lang=lang)
            texts = [text]
        return cid, texts


def customer_message(cid, text):
    """Handles one message and returns agent replies after any write-back has finished."""
    with lock_for(cid):
        conv = db.get_conversation(cid)
        if conv is None:
            raise KeyError(cid)
        db.message(cid, "customer", text)
        conv["replied"] = 1
        awb = conv["awb"]
        db.event(awb, "customer_replied")
        if conv["status"] == "human" and text.strip().lower() not in ("stop", "unsubscribe"):
            db.save(conv)
            return []
        tms = client(conv["api_key"])
        try:
            shipment = conv["data"].get("shipment") or tms.shipment(awb)
            conv["data"]["shipment"] = shipment
            result = agent.respond(conv, shipment, text)
        except TMSError:
            db.save(conv)
            return reply(conv, render("failed", conv["lang"]))

        if result.action:
            name, payload = result.action
            try:
                how = tms.write(awb, name, payload, ref=shipment["attempt"])
                db.event(awb, f"tms_{name}", result=how, **{k: v for k, v in payload.items() if k in ("date", "slot")})
                conv.update(state="closed", status="resolved", outcome=name, resolved_at=time.time())
                kw = {k: v for k, v in payload.items() if k in ("date", "slot")}
                out = render(f"done_{name}", conv["lang"], **kw)
            except TMSError as e:
                log.error("write failed awb=%s %s", awb, e)
                db.event(awb, "tms_write_failed", action=name)
                conv.update(status="human")
                out = render("failed", conv["lang"])
            db.save(conv)
            return reply(conv, out)

        if result.flag == "optout":
            if shipment["phone"]:
                db.run("INSERT OR IGNORE INTO optout VALUES(?,?)", phone_hash(shipment["phone"]), time.time())
            conv.update(state="closed", status="opted_out")
        elif result.flag == "abuse":
            conv.update(state="closed", status="closed")
        elif result.flag == "human":
            conv.update(status="human")
        if result.flag:
            db.event(awb, result.flag)
        db.save(conv)
        return reply(conv, result.reply)


def reply(conv, text):
    db.message(conv["id"], "agent", text)
    return [text]


def send_reminders():
    cutoff = time.time() - config.REMINDER_MINUTES * 60
    rows = db.run("SELECT id FROM conversations WHERE status='open' AND replied=0 AND reminded=0 AND created<?", cutoff)
    for row in rows:
        with lock_for(row["id"]):
            conv = db.get_conversation(row["id"])
            if conv["replied"] or conv["reminded"]:
                continue
            reply(conv, render("reminder", conv["lang"], awb=conv["awb"]))
            conv["reminded"] = 1
            db.save(conv)
            db.event(conv["awb"], "reminder_sent")
    return len(rows)


def poll_once():
    for ev in client(config.TMS_API_KEY).ndr_events():
        awb = ev.get("awb") or ev.get("awb_number")
        if awb and not db.one("SELECT 1 AS x FROM conversations WHERE awb=?", awb):
            try:
                start(awb)
            except TMSError as e:
                log.error("poll start failed %s: %s", awb, e)


def metrics():
    m = db.one("""SELECT COUNT(*) AS total,
        SUM(status!='opted_out' OR replied=1) AS contacted, SUM(replied) AS replied,
        SUM(status='resolved') AS resolved,
        SUM(status='resolved' AND outcome!='rto') AS rescued,
        SUM(status='human') AS needs_human, SUM(llm_calls) AS llm_calls,
        AVG(CASE WHEN resolved_at IS NOT NULL THEN resolved_at-created END) AS avg_seconds FROM conversations""")
    m = {k: v or 0 for k, v in m.items()}
    sent = db.one("SELECT COUNT(*) AS n FROM messages WHERE sender!='customer'")["n"]
    cost = sent * config.MSG_COST_INR + m["llm_calls"] * config.LLM_COST_INR
    m["rescued_pct"] = round(100 * m["rescued"] / m["contacted"], 1) if m["contacted"] else 0
    m["avg_minutes_to_resolve"] = round(m.pop("avg_seconds") / 60, 1)
    m["cost_per_rescue_inr"] = round(cost / m["rescued"], 2) if m["rescued"] else None
    return m
