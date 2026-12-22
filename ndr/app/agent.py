"""Dialogue policy. Pure function of (conversation, shipment, text): it proposes, service.py writes.
Nothing is written to the TMS without an explicit YES to a read-back."""
import re
from datetime import date, timedelta

from . import nlu
from .config import brand_config
from .templates import render


def reason_key(reason):
    r = reason.lower()
    if "address" in r:
        return "address"
    if "order" in r:
        return "not_ordered"
    if "refus" in r:
        return "refused"
    return "unreachable"


class Result:
    def __init__(self, reply=None, action=None, flag=None):
        self.reply, self.action, self.flag = reply, action, flag  # action = (name, payload)


def confirm(conv, action, payload, allowed):
    lang = conv["lang"]
    if action not in allowed:
        return Result(render("not_allowed", lang))
    conv["data"]["pending"] = [action, payload]
    conv["state"] = "confirm"
    kw = {k: v for k, v in payload.items() if k != "reason"}
    return Result(render(f"confirm_{action}", lang, **kw))


def respond(conv, shipment, text):
    data = conv["data"]
    conv["lang"] = nlu.detect_lang(text, conv["lang"])
    cfg = brand_config(shipment["brand"])
    if conv["lang"] not in cfg["languages"]:
        conv["lang"] = cfg["languages"][0]
    lang, allowed = conv["lang"], cfg["allowed_actions"]
    what = nlu.intent(text)

    if what == "stop":
        return Result(render("stop", lang), flag="optout")
    if conv["state"] == "closed":
        return Result(render("closed", lang))
    if what == "abuse":
        return Result(render("abuse", lang), flag="abuse")
    if what == "money":
        return Result(render("money", lang), flag="escalate")
    if what == "human":
        return Result(render("human", lang), flag="human")

    if conv["state"] == "confirm":
        action, payload = data["pending"]
        yn = nlu.yes_no(text)
        has_change = nlu.parse_date(text) or nlu.slot(text) or nlu.pincode(text)
        same = what in (None, "cancel" if action == "rto" else action)
        if yn is True and same and not has_change:
            return Result(action=(action, payload))
        if not has_change and same:
            if yn is False:
                conv["state"] = "open"
                data.pop("pending")
                return Result(render("unclear", lang))
            return confirm(conv, action, payload, allowed)
        conv["state"] = "open"  # customer changed their mind: fall through
        data.pop("pending")

    if conv["state"] == "address":
        pin = nlu.pincode(text)
        address = re.sub(r"(?<!\d)[1-9]\d{2}\s?\d{3}(?!\d)", "", text).strip(" ,.-")
        if what == "cancel":
            conv["state"] = "open"
        else:
            if len(address) > 10:
                data["address"] = address
            if pin:
                data["pincode"] = pin
            if not data.get("address"):
                return Result(render("ask_address", lang))
            if not data.get("pincode"):
                return Result(render("ask_pincode", lang))
            return check_address(conv, shipment, allowed)

    if what is None and not (nlu.parse_date(text) or nlu.slot(text) or nlu.pincode(text) or data.get("date")):
        what, called = nlu.llm_intent(text, [shipment["name"]])
        conv["llm_calls"] += int(called)
        if what in ("stop", "abuse", "money", "human"):
            return Result(render(what, lang), flag={"stop": "optout", "money": "escalate"}.get(what, what))

    if what == "cancel":
        return confirm(conv, "rto", {"reason": reason_key(shipment["reason"])}, allowed)
    if what == "prepaid" and shipment["payment_mode"] != "prepaid":
        return confirm(conv, "prepaid", {}, allowed)

    pin = nlu.pincode(text)
    if pin or what == "address":
        if "address" not in allowed:
            return Result(render("not_allowed", lang))
        conv["state"] = "address"
        address = re.sub(r"(?<!\d)[1-9]\d{2}\s?\d{3}(?!\d)", "", text).strip(" ,.-")
        data.pop("address", None)
        data.pop("pincode", None)
        if pin:
            data["pincode"] = pin
        if len(address) > 15 and (pin or re.search(r"\d", address)):
            data["address"] = address
        if not data.get("address"):
            return Result(render("ask_address", lang))
        if not pin:
            return Result(render("ask_pincode", lang))
        return check_address(conv, shipment, allowed)
    if what == "landmark":
        return confirm(conv, "landmark", {"landmark": text.strip()[:200]}, allowed)

    day, part = nlu.parse_date(text), nlu.slot(text)
    if day:
        today = date.today()
        if not today < day <= today + timedelta(days=7):
            return Result(render("ask_date", lang))
        data["date"] = day.isoformat()
    if data.get("date") and (day or part):
        return confirm(conv, "reschedule", {"date": data["date"], "slot": part or "anytime"}, allowed)
    if part or what == "reschedule" or (conv["state"] == "open" and nlu.yes_no(text)):
        return Result(render("ask_date", lang))
    if reason_key(shipment["reason"]) == "address" and len(text) > 25:
        conv["state"] = "address"
        data["address"] = text.strip()
        return Result(render("ask_pincode", lang))
    return Result(render("unclear", lang))


def check_address(conv, shipment, allowed):
    data = conv["data"]
    old = shipment["pincode"]
    if old and old[:2] != data["pincode"][:2]:
        return Result(render("far_pincode", conv["lang"]), flag="human")
    return confirm(conv, "address", {"address": data["address"], "pincode": data["pincode"]}, allowed)
