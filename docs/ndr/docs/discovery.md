# Discovery note — Dellivery NDR Rescue

**Source:** Dellivery client brief and kick-off transcript supplied in the pilot pack.  
**Pilot placement:** Five days.  
**Users and workflow below are derived from the supplied brief/transcript; pilot targets are proposals unless explicitly stated by the client.**

## 1. Users and needs

| User | Need / operational concern |
|---|---|
| Customer receiving a failed COD delivery | Resolve the delivery quickly in their language; correct address/landmark or choose another slot; clear STOP option |
| NDR desk agent (40-person desk in Gurugram) | See every case, know what the customer said, take over when needed, avoid repeated manual calls |
| Head of Last-Mile Operations | Reduce RTO, monitor rescue rate and resolution time, understand cost per rescued shipment |
| D2C brand | Recover deliverable orders without unauthorized discounts, refunds or other promises |
| TMS team / courier operations | Receive correct, confirmed and idempotent updates; never double-book a re-attempt |

## 2. Current process and problem

The client reports that about 18% of COD orders fail on the first attempt. The 40-person NDR desk currently works from a spreadsheet and calls customers manually. The brief says the desk reaches approximately 35% of customers, often after the shipment is already marked for return. Each RTO costs the brand approximately ₹150–₹200 in two-way freight, and high RTO rates are contributing to brand churn.

The kick-off adds that the NDR feed is paginated (50 per page), webhook events can be dropped, the TMS is intermittently unavailable, and the API is limited to 30 requests per minute per key. A write may succeed even when its response is lost; the TMS supports an `Idempotency-Key` header. The desk needs language handling for Roman-script Hinglish, Hindi script and Tamil. Address correction requires house number, landmark and a serviceable PIN code. One reminder is allowed; STOP must suppress future messages.

**As-is workflow:** first delivery attempt fails → NDR appears in TMS → desk finds the shipment in a spreadsheet → agent calls customer → agent manually updates TMS → shipment is re-attempted or returned to origin.

## 3. Success measures

The client explicitly states four-week outcomes: reduce pilot-brand RTO rate from 31% to below 24%, achieve re-attempt success above 70%, and keep median time to resolve under two hours. These are client goals, not measured results from this codebase.

| Metric | Definition for pilot reporting | Target / baseline |
|---|---|---|
| RTO rate | NDR shipments ending in RTO ÷ all NDR shipments, by pilot brand and cohort | Client goal: below 24%, from 31% |
| Re-attempt success | Successfully delivered shipments ÷ agent-scheduled re-attempts | Client goal: above 70% |
| Contact rate | Unique NDR customers reached ÷ eligible NDR customers | Current manual reach reported at ~35%; target to agree |
| Reply rate | Customers who reply ÷ customers contacted | Establish day-1 baseline |
| Rescue rate | Resolved non-RTO shipments ÷ eligible NDR shipments | Establish baseline and report by failure reason/language |
| Time to resolve | Time from NDR creation to confirmed TMS outcome | Client goal: median under 2 hours |
| Cost per rescue | Messaging + LLM + allocated operating cost ÷ rescued shipments | Ops head wants a defensible view around ₹10 |
| Wrong write-back rate | TMS actions requiring reversal ÷ all successful write-backs | Track from day one; no client numeric target supplied |

Do not compare pilot outcomes with the overall 18% first-attempt failure rate as though they are the same metric: the brief separately cites a 31% RTO rate for pilot brands.

## 4. Pilot scope

**In scope**
- Ingest NDRs using webhook and polling recovery.
- Start one chat per eligible shipment/NDR attempt.
- Text interaction in English, Hinglish, Hindi and Tamil.
- Resolve the main failure categories: unreachable, wrong address, not ordered and refused.
- Collect a new date/slot, corrected address/PIN/landmark, prepaid intent, or confirmed RTO request.
- Ask for explicit confirmation before mutating the TMS.
- Send one reminder when there is no reply, then route the case to operations.
- Give operations a searchable/filterable console, transcript, shipment timeline, human takeover and pilot metrics.
- Mask customer PII before third-party AI processing and in logs.
- Respect STOP and never promise refunds, discounts or free delivery.

**Out of scope for the five-day pilot**
- Payment collection or handling card/UPI credentials.
- Refunds, discounts or free-delivery offers.
- Route optimization or rider dispatch.
- Production WhatsApp Business onboarding unless credentials and approval are supplied.
- Outbound voice calling (bonus only).
- Full multi-tenant production hardening and horizontal scaling.

## 5. Constraints and policy

- TMS rate limit: 30 requests/minute per API key.
- NDR feed: paginated, 50 records per page per kick-off; webhook may drop events, so polling recovery is required.
- TMS failures: transient 500s and lost write responses; use retry/backoff, idempotency key and read-back verification.
- Re-attempt policy: today through three days ahead, excluding Sundays; allowed slots are morning, afternoon and evening.
- Address correction: collect house number, landmark and PIN; verify PIN serviceability through the TMS endpoint before writing.
- Customer contact: one reminder maximum; STOP invokes the TMS opt-out endpoint and blocks future contact.
- Brand policy: no promises of refunds, discounts or free delivery.
- Privacy: do not send customer phone numbers or addresses to third-party AI services or expose them in logs.

## 6. Risks and mitigations

| Risk | Mitigation / operational response |
|---|---|
| TMS write succeeds but response is lost | Deterministic idempotency key, durable outbox and read-before-resend verification |
| Duplicate NDR events or concurrent starts | Unique active conversation guard per AWB/key; persist attempt identity for production-grade deduplication |
| Webhook event is dropped | Poll paginated NDR feed and reconcile with already-seen events |
| 30 RPM limit is exceeded | Per-key limiter, backoff on 429 and avoid unnecessary shipment reads |
| Wrong date or slot is understood | Localized read-back and explicit YES; enforce the client's date/slot policy |
| PIN is invalid or not serviceable | Call TMS PIN serviceability endpoint before confirming/writing address |
| Wrong number or customer disputes order | Do not argue; explain return option, require explicit confirmation, escalate ambiguous cases |
| Abusive/off-topic message | Reply politely and close or hand over according to safety policy |
| PII reaches an LLM/log | Mask before external request and log emission; test with representative PII patterns |
| Customer opts out | Call remote opt-out endpoint, persist local suppression, and block future contact |
| Agent makes an unauthorized promise | Fixed templates and explicit tests for refunds/discounts/free delivery |
| Pilot metrics are misleading | Define denominators, segment by brand/reason/language, and compare with a control/cohort |

## 7. Pilot implementation trade-offs

- Deterministic rules handle common delivery intents; optional LLM classification is reserved for unclear language. This improves auditability and cost control but may miss unusual phrasing.
- Fixed multilingual templates reduce the risk of invented promises but are less conversational.
- Confirmation before every high-impact write adds a turn but reduces accidental shipment mutations.
- SQLite and in-process coordination are acceptable for a single-instance demonstration, not a horizontally scaled production service.
- A WhatsApp-style browser chat demonstrates the interaction flow; a real outbound messaging provider is needed for actual proactive customer reach.
