# Dellivery NDR Rescue

A multilingual, AI-assisted Non-Delivery Report (NDR) resolution pilot. The application uses FastAPI, SQLite, a rule-first conversation agent, optional masked LLM intent classification, a TMS adapter, a customer web chat and an operations console.

> **Status:** Pilot implementation. The local automated test suite passes, but the hosted TMS API contract and some brief requirements still need verification/implementation. See [Feature status](docs/FEATURE_STATUS.md) and [Architecture](ARCHITECTURE.md).

## What it does

- Starts a customer conversation from an AWB/NDR event.
- Supports English, Hinglish, Hindi and Tamil through language detection and fixed reply templates.
- Collects and confirms reschedule, address, landmark, prepaid or RTO actions before attempting a TMS write.
- Uses a TMS client with pagination, a per-key rate limiter, retries/backoff and idempotency/read-back checks.
- Stores conversations, messages, an AWB timeline and write outbox in SQLite.
- Provides an authenticated operations console with filters, conversation history, human takeover and basic metrics.
- Masks PII before optional LLM classification and in application logs/ops transcript responses.

## Architecture

See [ARCHITECTURE.md](ARCHITECTURE.md) for system diagrams, sequence flow, data model, security controls, decisions and known gaps.

## Repository layout

```text
.
├── README.md
├── ARCHITECTURE.md
├── ndr/
│   ├── app/                 # FastAPI, agent, NLU, TMS adapter, UI
│   ├── config/brands.json   # Per-brand policy
│   ├── docs/discovery.md    # Pilot discovery note
│   ├── eval/run_eval.py     # Sample conversation evaluation harness
│   ├── tests/               # Automated tests
│   ├── mock_tms.py          # Local mock TMS
│   ├── requirements.txt
│   ├── .env.example
│   └── Dockerfile
└── docs/
    ├── FEATURE_STATUS.md
    ├── TEST_LOG.md
    └── AI_USAGE.md
```

## Requirements

- Python 3.10+
- PowerShell on Windows, or a shell on macOS/Linux
- Git

## Run locally (Windows PowerShell)

Open two PowerShell terminals in the `ndr` directory.

**Terminal 1 — install and run the mock TMS:**

```powershell
python -m venv venv
.env\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn mock_tms:app --port 9000
```

**Terminal 2 — run the application:**

```powershell
cd path\to\dellivery-ndr-agent\ndr
.env\Scripts\Activate.ps1
$env:TMS_BASE_URL="http://localhost:9000"
$env:CONSOLE_TOKEN="replace-with-a-local-token"
$env:ENABLE_EVAL_HOOKS="true"
$env:POLL_SECONDS="0"
python -m uvicorn app.main:app --port 8000 --reload
```

Open:

- Operations console: http://localhost:8000/console
- API docs: http://localhost:8000/docs

Enter the same value used for `CONSOLE_TOKEN` when the console prompts for it. Use a sample AWB such as `AWB0001`, then select **Start chat** and open the customer view.

## Run locally (macOS/Linux)

From `ndr/`:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Terminal 1:

```bash
python -m uvicorn mock_tms:app --port 9000
```

Terminal 2:

```bash
export TMS_BASE_URL=http://localhost:9000
export CONSOLE_TOKEN='replace-with-a-local-token'
export ENABLE_EVAL_HOOKS=true
export POLL_SECONDS=0
python -m uvicorn app.main:app --port 8000 --reload
```

## Environment variables

Copy `ndr/.env.example` to `ndr/.env` and set values in your environment/deployment platform. The application currently reads environment variables directly; it does not automatically load `.env` with python-dotenv.

| Variable | Purpose |
|---|---|
| `TMS_BASE_URL` | TMS API base URL |
| `TMS_API_KEY` | Server-side TMS API key |
| `TMS_RPM` | Rate limit per API key (default 30) |
| `DB_PATH` | SQLite database path |
| `CONSOLE_TOKEN` | Required console API token |
| `ENABLE_EVAL_HOOKS` | Set `true` to enable evaluator routes |
| `ANTHROPIC_API_KEY` | Optional LLM intent fallback |
| `LLM_MODEL` | Optional Anthropic model |
| `REMINDER_MINUTES` | One-reminder delay |
| `POLL_SECONDS` | NDR polling interval; `0` disables polling |
| `MSG_COST_INR` | Assumed per-message cost for metrics |
| `LLM_COST_INR` | Assumed per-call LLM cost for metrics |

Never commit real credentials. `.env` and SQLite database files are ignored by Git.

## Evaluation API (required paths)

Enable with `ENABLE_EVAL_HOOKS=true`.

**Start a conversation**

```http
POST /api/eval/conversations
Content-Type: application/json

{"awb":"AWB0001","tms_api_key":"YOUR_SANDBOX_KEY"}
```

Response shape:

```json
{
  "conversation_id": "conversation-id",
  "messages": [{"text": "Initial localized message"}]
}
```

**Send a customer message**

```http
POST /api/eval/conversations/CONVERSATION_ID/messages
Content-Type: application/json

{"text":"Tomorrow evening"}
```

Response shape:

```json
{"messages":[{"text":"Please confirm ... Reply YES or NO."}]}
```

The message endpoint returns after the synchronous agent/TMS handling completes. Keep these paths and JSON field names unchanged for the automated evaluator.

## Test suite

From `ndr/` with the virtual environment active:

```powershell
pytest -q
```

Latest local run recorded in [docs/TEST_LOG.md](docs/TEST_LOG.md). The tests cover multilingual rescheduling, confirmation-before-write, lost write response, transient 500 retries, address PIN collection, RTO confirmation, STOP suppression, no refund/discount promises, PII masking, pagination, console auth, rate limiting and ambiguous confirmations.

## Sample-data evaluation harness

The harness is at `ndr/eval/run_eval.py`. Its loader currently expects JSON/JSONL fields such as `turns` or `messages` and an `expected_outcome`/`outcome`/`label`. The code comments explicitly say the real pilot-pack field mapping may need adjustment. Inspect and map the supplied sample conversation schema before treating any accuracy figure as representative.

Example:

```powershell
cd ndr
python -m eval.run_eval ..\1797841775583-dellivery_pack_v1.1\sample_conversations.jsonl
```

## Demo credentials

For a local demo only, set your own `CONSOLE_TOKEN` in the terminal and enter that same token in the console. There is no hard-coded production login. Use the local mock AWBs (for example `AWB0001`); use a sandbox tenant key only when testing the hosted sandbox.

## AI usage log

See [docs/AI_USAGE.md](docs/AI_USAGE.md). Complete it honestly with the tools actually used, what they assisted with, what was manually reviewed, and where AI was not used.

## Current status and limitations

See [docs/FEATURE_STATUS.md](docs/FEATURE_STATUS.md). In particular, the hosted TMS endpoint contract is not yet verified; remote STOP endpoint integration and actual PIN serviceability checks are not implemented; the date rules need to be tightened to match the brief; and this repository does not yet include a production WhatsApp provider.

## License

Add a license before accepting external contributions or distributing this project.
