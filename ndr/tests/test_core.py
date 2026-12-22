import os
import tempfile

os.environ.update(DB_PATH=tempfile.mktemp(), ENABLE_EVAL_HOOKS="true", CONSOLE_TOKEN="t", TMS_RPM="100000",
                  ANTHROPIC_API_KEY="", POLL_SECONDS="0")

import pytest
from fastapi.testclient import TestClient

import mock_tms
from app import main, service
from app.pii import mask
from app.tms import RateLimiter, TMSClient


@pytest.fixture(autouse=True)
def wire(monkeypatch):
    mock_tms.FAIL_RATE, mock_tms.LOSE_RATE = 0, 0
    http = TestClient(mock_tms.app, raise_server_exceptions=False)
    monkeypatch.setattr(service, "client", lambda key: TMSClient(key or "k", http=http, backoff=0.001))


api = TestClient(main.app)


def chat(awb, *texts):
    cid = api.post("/api/eval/conversations", json={"awb": awb, "tms_api_key": "k"}).json()["conversation_id"]
    out = [api.post(f"/api/eval/conversations/{cid}/messages", json={"text": t}).json()["messages"] for t in texts]
    return cid, out


def writes(awb):
    return [a for w, a in mock_tms.WRITES if w == awb]


@pytest.mark.parametrize("awb,first", [("AWB0004", "deliver tomorrow evening"), ("AWB0008", "kal shaam ko bhej do"),
                                       ("AWB0012", "कल शाम को भेज दीजिए"), ("AWB0016", "நாளை மாலை அனுப்புங்கள்")])
def test_reschedule_in_four_languages(awb, first):
    chat(awb, first)
    assert writes(awb) == []  # nothing before confirmation
    chat(awb, "yes")
    assert writes(awb) == ["reattempt"]
    assert mock_tms.SHIPMENTS[awb]["reattempt_slot"] == "evening"


def test_lost_response_never_double_writes():
    mock_tms.LOSE_RATE = 1.0
    _, out = chat("AWB0020", "tomorrow morning", "yes")
    assert writes("AWB0020") == ["reattempt"] and "scheduled" in out[-1][0]["text"]


def test_random_500s_are_retried():
    mock_tms.FAIL_RATE = 0.3
    mock_tms.random.seed(3)
    chat("AWB0024", "tomorrow", "yes")
    assert writes("AWB0024") == ["reattempt"]


def test_address_needs_pincode():
    _, out = chat("AWB0001", "new address: Flat 4, Gandhi Nagar, Chennai", "600020", "yes")
    assert "pincode" in out[0][0]["text"].lower()
    assert mock_tms.SHIPMENTS["AWB0001"]["consignee"]["pincode"] == "600020"


def test_cancel_confirms_rto():
    chat("AWB0003", "I don't want it", "yes")
    assert mock_tms.SHIPMENTS["AWB0003"]["status"] == "rto_confirmed"


def test_no_is_not_a_write():
    chat("AWB0007", "cancel it", "no")
    assert writes("AWB0007") == []


def test_stop_opts_out_and_blocks_recontact():
    chat("AWB0028", "STOP")
    _, texts = service.start("AWB0028", "k")
    assert texts == [] and writes("AWB0028") == []


def test_never_promises_money():
    _, out = chat("AWB0032", "give me a refund or discount")
    assert "can't offer or promise" in out[0][0]["text"] and writes("AWB0032") == []


def test_pii_masked():
    masked = mask("Ravi, 9876543210, a@b.com, Flat 4 Gandhi Nagar 600020", ["Ravi"])
    for secret in ("9876543210", "a@b.com", "Gandhi", "600020", "Ravi"):
        assert secret not in masked


def test_pagination_and_console_auth():
    assert len(list(TMSClient("k", http=TestClient(mock_tms.app)).ndr_events(limit=40))) == 250
    assert api.get("/api/ops/metrics").status_code == 401
    assert api.get("/api/ops/metrics", headers={"X-Console-Token": "t"}).json()["resolved"] >= 0


def test_rate_limiter_blocks():
    import time
    limiter, start = RateLimiter(2, window=0.2), time.monotonic()
    for _ in range(3):
        limiter.acquire("x")
    assert time.monotonic() - start >= 0.2


@pytest.mark.parametrize("awb,second", [("AWB0036", "not ok"), ("AWB0040", "ok cancel it")])
def test_ambiguous_yes_never_reschedules(awb, second):
    chat(awb, "tomorrow evening", second)
    assert writes(awb) == []
