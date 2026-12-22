# Feature status and requirement traceability

This status reflects the source code in this repository at the time of this documentation update. It is not a claim that every client requirement is complete.

| Requirement | Current status | Evidence / gap |
|---|---|---|
| M1 Discovery note | **Present** | `ndr/docs/discovery.md` updated from client brief and kick-off transcript |
| M2 TMS retries/backoff | **Implemented in client; sandbox contract unverified** | `ndr/app/tms.py`; retries 5xx/429/transport errors |
| M2 Rate limiting | **Implemented in-process** | Sliding-window limiter per API key; not shared across multiple instances |
| M2 Pagination | **Implemented with assumed response shapes** | Cursor/page-number handling in `TMSClient.ndr_events`; hosted schema must be checked |
| M2 Idempotent writes | **Implemented against assumed contract** | Deterministic key, `Idempotency-Key`, local outbox and read-back check |
| M3 Reason-based start | **Partially implemented** | Initial templates map address/not-ordered/refused/unreachable; validate against real TMS reason codes |
| M3 Multilingual chat | **Implemented for text templates / basic NLU** | English, Hinglish, Hindi, Tamil; not a guarantee of broad language understanding |
| M3 Reschedule/address/landmark/prepaid/RTO | **Partially implemented** | Dialogue and write paths exist; serviceability and exact client date rules need work |
| M3 One reminder | **Implemented in local workflow** | Background loop sends one reminder after `REMINDER_MINUTES`; no real external delivery transport |
| M3 Polite abuse handling | **Implemented via rules/templates** | Keyword-based abuse handling; imperfect classifier |
| M4 TMS write-back | **Implemented against assumed API** | Verify endpoint names, auth and payload with hosted sandbox |
| M4 Shipment timeline | **Implemented locally** | `timeline` table and ops detail API |
| M5 Ops filters and conversation view | **Implemented** | Status/reason/AWB filters and transcript/timeline |
| M5 Human takeover | **Partially implemented** | Ownership state and human messages are stored; outbound human delivery is not connected to a real channel |
| M5 Metrics | **Basic metrics implemented** | Contacted/replied/resolved/rescued %, average resolution time and estimated cost |
| M6 PII masking | **Partially implemented** | LLM prompt, application logs and ops transcript masking; masking is pattern-based and not a complete privacy boundary |
| M6 No refund/discount promises | **Implemented in templates/rules** | Fixed money response; test exists |
| M6 STOP | **Partially implemented** | Local phone-hash suppression exists; required remote TMS opt-out endpoint is not called |
| G1 Evaluation harness | **Present, dataset mapping incomplete** | `ndr/eval/run_eval.py`; inspect supplied 300-conversation schema and adapt field mapping before reporting accuracy |
| G1 Cost per rescue | **Basic estimate present** | Configurable assumed message/LLM costs; not actual provider billing |
| G2 Per-brand config | **Partially implemented** | `ndr/config/brands.json` contains tone/languages/allowed actions; tone is stored but not actively used to vary template wording |
| Bonus voice calls | **Not implemented** | No voice provider integration |
| Bonus PIN serviceability | **Not implemented** | Current check compares PIN prefixes; no remote serviceability API call |
| Bonus Hindi/Tamil script | **Partially implemented** | Fixed Hindi/Tamil templates and script detection; free-form Roman/Indic handling is limited |

## Release blockers before claiming full compliance

1. Verify the hosted TMS API contract in its live documentation.
2. Implement remote STOP/opt-out endpoint call and test that it prevents all subsequent contact.
3. Implement actual PIN serviceability lookup and reject unserviceable PINs.
4. Enforce the exact re-attempt window (today through three days ahead) and exclude Sundays; current code allows up to seven days and does not reject Sundays.
5. Enable polling in deployment and prove recovery of dropped webhook events.
6. Map the actual sample-conversation JSONL schema, run the complete evaluation, and publish measured results.
7. Connect a real outbound channel if the deployment is expected to initiate contact/reminders outside an already-open browser session.
