"""Local stand-in for the TMS, matching the contract assumed in app/tms.py.
FAIL_RATE = random 500s; LOSE_RATE = write succeeds but returns 500."""
import os
import random

from fastapi import FastAPI, HTTPException, Request

FAIL_RATE = float(os.getenv("FAIL_RATE", "0.1"))
LOSE_RATE = float(os.getenv("LOSE_RATE", "0.2"))
REASONS = ["customer_unreachable", "wrong_address", "not_ordered", "refused"]

app = FastAPI()
SHIPMENTS = {
    f"AWB{i:04d}": {
        "awb": f"AWB{i:04d}", "brand": "DemoBrand" if i % 5 == 0 else "Acme", "status": "ndr",
        "ndr_reason": REASONS[i % 4], "attempt_count": 1, "payment_mode": "cod", "cod_amount": 799,
        "consignee": {"name": "Test User", "phone": f"98{i:08d}", "address": "12 Test Street", "pincode": "600001"},
    } for i in range(1, 251)
}
WRITES = []


def flaky(rate):
    if random.random() < rate:
        raise HTTPException(500, "random failure")


def find(awb):
    if awb not in SHIPMENTS:
        raise HTTPException(404)
    return SHIPMENTS[awb]


@app.get("/v1/ndr-events")
def events(page: int = 1, limit: int = 100):
    flaky(FAIL_RATE)
    items = list(SHIPMENTS)
    chunk = items[(page - 1) * limit: page * limit]
    return {"data": [{"awb": a} for a in chunk], "page": page, "has_more": page * limit < len(items)}


@app.get("/v1/shipments/{awb}")
def shipment(awb: str):
    flaky(FAIL_RATE)
    return find(awb)


@app.post("/v1/shipments/{awb}/{action}")
async def write(awb: str, action: str, request: Request):
    s, body = find(awb), await request.json()
    flaky(FAIL_RATE)
    if action == "reattempt":
        s.update(reattempt_date=body["date"], reattempt_slot=body["slot"])
    elif action == "address":
        s["consignee"].update({k: body[k] for k in ("address", "pincode") if k in body})
        if "landmark" in body:
            s["landmark"] = body["landmark"]
    elif action == "payment-mode":
        s["payment_mode"] = body["payment_mode"]
    elif action == "rto":
        s["status"] = "rto_confirmed"
    else:
        raise HTTPException(404)
    WRITES.append((awb, action))
    flaky(LOSE_RATE)
    return {"ok": True}
