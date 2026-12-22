# Discovery note: Dellivery NDR agent

> Written from the problem statement only. Add findings from the client brief and kick-off transcript before submitting.

## Users
| User | Need |
|---|---|
| Ops agent | See what failed, step in when the bot can't, stop dialling everyone |
| Ops head | Fewer RTOs, proof of savings, no wrong write-backs |
| Brand (2,000 D2C) | Recovered COD revenue, on-brand tone, no unapproved promises |
| Customer | Fix delivery quickly in their own language, opt out easily |

## Today
Delivery fails → NDR raised in TMS → ops calls the customer by hand → updates TMS → re-attempt or RTO.
About 18% of COD first attempts fail; each RTO costs the brand ₹150 to ₹200. Calling does not scale.

## Success metrics
Baselines are to be measured on day 1; targets are proposals to agree with the ops head.

| Metric | Definition | Pilot target |
|---|---|---|
| RTO rate | NDRs ending in RTO / all NDRs, against a manual-calling control group | 10% relative reduction |
| Re-attempt success | Agent-scheduled re-attempts delivered / scheduled | 60% |
| Reply rate | Conversations with a customer reply / contacted | 45% |
| Wrong write-back rate | Outcomes ops had to reverse / write-backs | below 0.5% |
| Time to resolve | NDR received to TMS updated | under 2 hours median |
| Cost per rescue | Messaging + LLM cost / rescued shipments | under ₹10 |

## Scope
Four failure reasons; text chat in English, Hinglish, Hindi, Tamil; reschedule, address, landmark, prepaid intent, RTO;
one reminder; opt-out; human takeover; console and metrics.

## Non-scope
Payment collection, refunds, discounts, voice calls, production WhatsApp onboarding, route planning.

## Decisions and trade-offs
- Rules drive the dialogue; the LLM only classifies what rules miss. Cheaper and auditable, weaker on free-form phrasing.
- Every write needs an explicit YES. One extra turn, far fewer wrong reschedules.
- Customer text is templated, so the agent cannot invent promises.

## Risks
| Risk | Mitigation |
|---|---|
| TMS loses the response to a successful write | Idempotency key, read-back before resend |
| 30 requests/min cap | Per-key limiter, cached shipment per conversation |
| Rider marked "refused" falsely | Customer can still reschedule; track by rider and hub |
| Misread language or date | Read-back confirmation, human takeover |
| Fake RTO confirmation from a wrong number | Confirmation turn, unguessable chat link |
| PII exposure | Masking in LLM prompts, logs and console transcripts |
