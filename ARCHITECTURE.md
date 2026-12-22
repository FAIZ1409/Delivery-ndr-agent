# Dellivery NDR Rescue — Architecture

> **Implementation note:** This document describes the code currently in this repository, not an idealized target system. Items marked **Not implemented / verify** are known gaps and must not be presented as completed features.

## 1. System context

Dellivery's NDR workflow starts when a first delivery attempt fails. The pilot aims to contact customers in their preferred language, collect a confirmed resolution, write that resolution to the Transport Management System (TMS), and give operations staff visibility and takeover controls.

The current implementation is a single-process FastAPI application backed by SQLite. It provides a WhatsApp-style web chat, an operations console, a TMS client, and a local mock TMS for development and tests.

## 2. High-level architecture

```mermaid
flowchart TD
    TMS[TMS sandbox / local mock TMS]
    POLL[Optional NDR polling worker]
    HOOK[Authenticated NDR webhook]
    API[FastAPI application]
    SVC[Conversation service / orchestrator]
    AGENT[Dialogue policy]
    NLU[Rule-based multilingual NLU]
    LLM[Optional Anthropic intent fallback<br/>PII-masked input]
    TMSCLIENT[TMS client<br/>rate limiter + retries + idempotency]
    DB[(SQLite<br/>conversations, messages,<br/>timeline, outbox, opt-outs)]
    CHAT[Customer web chat]
    OPS[Operations console]

    TMS --> POLL
    TMS --> TMSCLIENT
    POLL --> SVC
    HOOK --> SVC
    CHAT --> API
    OPS --> API
    API --> SVC
    SVC --> AGENT
    AGENT --> NLU
    NLU -. unclear intent .-> LLM
    AGENT --> SVC
    SVC <--> DB
    SVC --> TMSCLIENT
    TMSCLIENT <--> TMS
    API --> CHAT
    API --> OPS
```

### Main components

| Component | Code | Responsibility |
|---|---|---|
| HTTP/API layer | `app/main.py` | Customer chat, ops APIs, webhook, evaluation hooks, background task |
| Orchestrator | `app/service.py` | Starts conversations, routes messages, applies actions, reminders, polling and metrics |
| Dialogue policy | `app/agent.py` | State transitions, confirmation-before-write policy, allowed actions and escalation flags |
| Language understanding | `app/nlu.py` | English/Hinglish/Hindi/Tamil intent, date, slot, PIN and yes/no parsing; optional LLM fallback |
| Reply templates | `app/templates.py` | Fixed multilingual prompts and confirmation/completion messages |
| TMS adapter | `app/tms.py` | Normalization, pagination, per-key rate limiting, retries, idempotency and read-back verification |
| Persistence | `app/db.py` | SQLite tables and serialized database access |
| PII controls | `app/pii.py` | Masking for LLM input, application logs and ops transcript display |
| Brand policy | `config/brands.json` | Brand display name, tone, supported languages and allowed actions |
| Customer UI | `app/static/chat.html` | Browser-based chat interface |
| Ops UI | `app/static/console.html` | Filters, conversation/timeline view, takeover and metrics |
| Local TMS | `mock_tms.py` | Development mock with pagination and configurable random failures |

## 3. Main request and conversation flow

```mermaid
sequenceDiagram
    participant T as TMS
    participant A as FastAPI / Service
    participant D as Dialogue Agent
    participant DB as SQLite
    participant C as Customer
    participant O as Ops

    T->>A: NDR webhook or optional poll result
    A->>T: GET shipment by AWB
    T-->>A: Shipment + NDR reason + customer fields
    A->>DB: Create/reuse conversation; timeline event
    A-->>C: Initial localized message / chat URL
    C->>A: Customer message
    A->>DB: Store message and customer_replied event
    A->>D: Current state + shipment + message
    D-->>A: Ask / clarify / confirm / flag / proposed action
    alt Action requires confirmation
        A-->>C: Read-back; ask YES or NO
        C->>A: Explicit confirmation
        A->>D: Confirm pending action
        D-->>A: Structured action + payload
        A->>T: Write with Idempotency-Key
        alt Successful response or verified prior write
            T-->>A: Success / read-back matches
            A->>DB: Mark outbox done; timeline + resolved outcome
            A-->>C: Localized completion message
        else Write cannot be verified
            A->>DB: Mark timeline failure; hand off to human
            A-->>C: Not confirmed; team follow-up message
        end
    else Human / STOP / abuse / unclear
        A->>DB: Update state and timeline
        A-->>C: Safe fixed response where applicable
    end
    O->>A: Authenticated ops request
    A-->>O: Conversation, masked transcript, timeline and metrics
```

## 4. Conversation state and outcomes

The conversation row stores a state and status separately.

- **State** represents the dialogue step (for example `open`, `confirm`, `address`, `closed`).
- **Status** represents operational ownership/lifecycle (`open`, `human`, `resolved`, `closed`, `opted_out`).
- A pending action is stored in the conversation's JSON `data` field. The agent reads back the proposed action and waits for an explicit affirmative response before proposing a TMS write.
- A negative or changed response clears the pending action rather than writing it.

Supported action names in the application layer:

| Agent action | TMS operation mapping | Collected data |
|---|---|---|
| `reschedule` | `POST /v1/shipments/{awb}/reattempt` | Date and slot |
| `address` | `POST /v1/shipments/{awb}/address` | Address and PIN; optional landmark |
| `landmark` | `POST /v1/shipments/{awb}/address` | Landmark |
| `prepaid` | `POST /v1/shipments/{awb}/payment-mode` | Payment mode set to prepaid |
| `rto` | `POST /v1/shipments/{awb}/rto` | Reason |

The app uses fixed response templates in English, Hinglish, Hindi and Tamil. The LLM, when configured, is an intent-classification fallback only; it does not generate customer-facing messages or authorize writes.

## 5. Data model

```mermaid
erDiagram
    CONVERSATIONS ||--o{ MESSAGES : contains
    CONVERSATIONS ||--o{ OUTBOX : initiates
    CONVERSATIONS }o--|| SHIPMENT_TIMELINE : references
    CONVERSATIONS {
        text id PK
        text awb
        text brand
        text reason
        text lang
        text state
        text status
        text outcome
        text data
        text api_key
        real created
        real updated
        real resolved_at
        int replied
        int reminded
        int llm_calls
    }
    MESSAGES {
        int id PK
        text conversation_id FK
        text sender
        text text
        real ts
    }
    SHIPMENT_TIMELINE {
        int id PK
        text awb
        text event
        text detail
        real ts
    }
    OUTBOX {
        text key PK
        text awb
        text action
        text payload
        text status
        real ts
    }
    OPTOUT {
        text phone_hash PK
        real ts
    }
```

| Table | Purpose |
|---|---|
| `conversations` | One chat workflow per AWB/API-key combination; stores current state, outcome and action context |
| `messages` | Ordered customer, agent and human messages |
| `timeline` | Append-only operational events keyed by AWB |
| `outbox` | Idempotency key, action payload and write status |
| `optout` | SHA-256 hash of the last 10 phone digits for local suppression |

The shipment itself remains authoritative in the TMS. The local database stores workflow state and a cached shipment snapshot in the conversation JSON data.

## 6. TMS resilience and idempotency

The adapter centralizes TMS assumptions in `app/tms.py`.

- A sliding-window limiter is applied per API key; the default is 30 requests per 60 seconds.
- GET and write requests retry transient transport errors, HTTP 5xx and HTTP 429 responses, with exponential backoff and `Retry-After` support.
- NDR event retrieval follows cursor or page-number pagination.
- Each write gets a deterministic SHA-256 idempotency key derived from API key, AWB, action, payload and NDR attempt reference.
- The key is sent in the `Idempotency-Key` header and recorded in the local outbox.
- If a previous write may have succeeded but its response was lost, the client reads the shipment and checks whether the intended state is already present before retrying.
- The application only marks the conversation resolved after the write call returns success or verified completion.

**Important integration caveat:** The endpoint paths, auth headers, payloads and response normalization in `app/tms.py` are assumptions. The existing README explicitly says these have not yet been verified against the hosted sandbox documentation. Verify the real contract before deployment. The local `mock_tms.py` is not proof of hosted sandbox compatibility.

## 7. Security, privacy and safety

Implemented controls:

- LLM fallback receives `mask(text, names)` rather than raw customer text.
- Application log messages pass through a masking logging filter.
- Operations conversation details mask transcript text before returning it.
- The console API fails closed unless `CONSOLE_TOKEN` is configured and supplied as `X-Console-Token`.
- Customer chat uses a high-entropy conversation ID as its access token.
- Customer-facing responses use fixed templates; refunds and discounts are explicitly not promised.
- A STOP message is recorded against a hash of the shipment phone number and future local starts are suppressed.

**Known gaps to resolve before production:**

1. The brief requires calling the TMS opt-out endpoint. Current code stores a local hashed opt-out only; it does not call a remote opt-out endpoint.
2. The brief describes a TMS PIN-code serviceability endpoint. Current code only compares the first two PIN digits with the old PIN; it does not call the serviceability API.
3. SQLite stores API keys and message content without encryption. Use managed secrets and a production database with encryption/access controls.
4. Customer chat links are bearer links. Add expiry, revocation and stronger identity/abuse protections before production.
5. The limiter and per-conversation locks are process-local. Run one application instance as currently documented; use shared coordination for horizontal scaling.
6. Human replies are stored in the message history, but the current human-send endpoint does not deliver through an external messaging provider.

## 8. Deployment topology and configuration

The included Dockerfile starts the FastAPI app on `PORT` (default 8000) and expects persistent storage at `/data`. The local mock TMS is a separate process and is not started by the Dockerfile.

Key environment variables (see `ndr/.env.example`):

| Variable | Purpose |
|---|---|
| `TMS_BASE_URL` | Hosted or local TMS base URL |
| `TMS_API_KEY` | Server-side TMS credential |
| `TMS_RPM` | Per-process rate limit; default 30 |
| `DB_PATH` | SQLite file path |
| `CONSOLE_TOKEN` | Required ops-console API token |
| `ENABLE_EVAL_HOOKS` | Enables required evaluation endpoints |
| `ANTHROPIC_API_KEY` | Optional intent fallback |
| `LLM_MODEL` | Optional Anthropic model name |
| `REMINDER_MINUTES` | Delay before one reminder |
| `POLL_SECONDS` | Polling interval; `0` disables polling |
| `MSG_COST_INR`, `LLM_COST_INR` | Configurable cost assumptions for dashboard estimate |

Do not commit `.env`, API keys, customer data, or production database files.

## 9. Evaluation endpoints

When `ENABLE_EVAL_HOOKS=true`, these exact paths are registered:

- `POST /api/eval/conversations` — request body `{"awb":"...","tms_api_key":"..."}`; response includes `conversation_id` and `messages: [{"text":"..."}]`.
- `POST /api/eval/conversations/{id}/messages` — request body `{"text":"..."}`; returns agent replies after the message handler completes its TMS action.

The evaluator should use a sandbox tenant key. Never expose a real TMS key in browser code or commit it to the repository.

## 10. Known limitations and next engineering steps

| Priority | Gap / risk | Recommended next step |
|---|---|---|
| P0 | Hosted TMS contract not verified | Verify every endpoint, auth scheme, payload, pagination and write response against sandbox docs |
| P0 | Remote STOP endpoint not called | Implement and test remote opt-out before claiming full compliance |
| P0 | PIN serviceability endpoint not called | Integrate the documented endpoint; block address writes on non-serviceable PINs |
| P0 | Date policy differs from brief | Enforce today through 3 days ahead and reject Sundays (current parser allows up to 7 days) |
| P1 | Polling is disabled by default | Configure `POLL_SECONDS` and test recovery/replay; webhook alone is not sufficient |
| P1 | No real outbound WhatsApp transport | Connect an approved WhatsApp/Twilio/Telegram provider for proactive messages and reminders |
| P1 | Single-process SQLite/locks | Move to shared DB, distributed rate limiting and durable background jobs before scaling |
| P1 | No authenticated customer identity | Add expiring signed links or channel identity verification |
| P2 | Evaluation harness field mapping is provisional | Map the supplied 300-conversation dataset schema, run full evaluation and publish accuracy/cost results |

## 11. Architecture decisions and trade-offs

- **Rules-first, LLM-second:** deterministic intent and slot parsing is cheap, inspectable and safe for high-impact actions. LLM classification is only a fallback for unclear text.
- **Confirmation before mutation:** one extra customer turn prevents accidental reschedules, address changes or RTO decisions.
- **Templates over generated replies:** reduces hallucinated delivery promises and keeps language consistent, at the cost of less natural responses.
- **SQLite for the five-day pilot:** quick to deploy and inspect, but not suitable for multi-instance production.
- **Webhook plus polling design:** webhook offers low latency; polling is needed to recover dropped webhook events. Polling is implemented but disabled by default.
- **Read-after-uncertain-write:** handles a successful TMS mutation whose response is lost, avoiding blind duplicate reschedules.
