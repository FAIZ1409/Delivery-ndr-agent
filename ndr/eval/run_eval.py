"""Outcome accuracy on sample conversations, no TMS writes.
Input: JSON array or JSONL. Each item needs customer turns and an expected outcome
(reschedule | address | landmark | prepaid | rto | optout | abuse | human | none).
Adjust load()/turns_of()/expected_of() to the pack's real field names.
Usage: python -m eval.run_eval path/to/conversations.jsonl"""
import json
import sys
from collections import Counter

from app import agent, config

SHIPMENT = {"brand": "", "reason": "customer_unreachable", "payment_mode": "cod", "pincode": "", "name": ""}


def load(path):
    text = open(path, encoding="utf-8").read().strip()
    return json.loads(text) if text.startswith("[") else [json.loads(x) for x in text.splitlines() if x.strip()]


def turns_of(item):
    turns = item.get("turns") or item.get("messages") or []
    return [t if isinstance(t, str) else t.get("text", "") for t in turns
            if isinstance(t, str) or str(t.get("role") or t.get("sender") or "").lower() in ("customer", "user")]


def expected_of(item):
    return str(item.get("expected_outcome") or item.get("outcome") or item.get("label"))


def predict(turns, reason):
    shipment = {**SHIPMENT, "reason": reason}
    conv = {"lang": "en", "state": "open", "data": {}, "llm_calls": 0}
    for text in turns:
        r = agent.respond(conv, shipment, text)
        if r.action:
            return r.action[0], conv["llm_calls"]
        if r.flag:
            return {"escalate": "human"}.get(r.flag, r.flag), conv["llm_calls"]
    pending = conv["data"].get("pending")
    return (pending[0] if pending else "none"), conv["llm_calls"]


def main(path):
    items = load(path)
    hits, calls, misses = 0, 0, Counter()
    for item in items:
        got, n = predict(turns_of(item), item.get("reason") or item.get("ndr_reason") or "")
        calls += n
        if got == expected_of(item):
            hits += 1
        else:
            misses[(expected_of(item), got)] += 1
    print(f"accuracy {hits}/{len(items)} = {100 * hits / max(len(items), 1):.1f}%")
    rescued = hits - sum(1 for i in items if expected_of(i) not in ("reschedule", "address", "landmark", "prepaid"))
    cost = calls * config.LLM_COST_INR + sum(len(turns_of(i)) + 1 for i in items) * config.MSG_COST_INR
    if rescued > 0:
        print(f"estimated cost per rescued shipment: Rs {cost / rescued:.2f}")
    for (want, got), n in misses.most_common(10):
        print(f"  expected {want}, got {got}: {n}")


if __name__ == "__main__":
    main(sys.argv[1])
