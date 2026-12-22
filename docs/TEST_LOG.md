# Test log

## Local automated test run

**Command**

```powershell
pytest -q
```

**Environment:** Local validation using FastAPI `TestClient` and the included `mock_tms.py`. The test fixture disables mock random failures except in tests that explicitly enable them.

**Result at documentation time**

```text
................                                                         [100%]
16 passed in 2.03s
```

## Coverage represented by the current test suite

- Rescheduling in English, Hinglish, Hindi and Tamil.
- No TMS write before explicit customer confirmation.
- Successful write when the mock TMS loses the response after applying the mutation (no duplicate write).
- Retry behavior with intermittent mock 500 responses.
- Address flow requires a PIN before confirmation/write.
- Confirmed cancellation writes an RTO outcome.
- A negative confirmation does not write.
- STOP stores a local opt-out and suppresses a subsequent local start.
- Refund/discount request does not result in a promise or TMS write.
- PII masking for sample name, phone, email, address and PIN.
- Pagination and console authentication.
- Sliding-window rate limiter.
- Ambiguous confirmation messages do not trigger a reschedule.

## Important test limitations

- These tests run against the local mock TMS, not the hosted sandbox.
- They do not prove the hosted API endpoint/payload/auth contract is correct.
- They do not test the remote TMS opt-out endpoint or PIN serviceability endpoint; those integrations are not implemented.
- The 300-sample evaluation harness has not been run against a verified mapping of the supplied dataset schema. Do not publish an accuracy or cost-per-rescue score until that run is complete.
- The 16 passing tests are not evidence of production load, multi-instance concurrency, security penetration or real WhatsApp delivery.
