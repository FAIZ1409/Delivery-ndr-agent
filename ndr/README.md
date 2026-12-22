# Dellivery NDR agent

FastAPI + SQLite. NDR → agent → web chat → TMS write-back → ops console.

## Run locally
```bash
pip install -r requirements.txt
uvicorn mock_tms:app --port 9000
CONSOLE_TOKEN=choose-one ENABLE_EVAL_HOOKS=true uvicorn app.main:app --port 8000
```
Open `http://localhost:8000/console`, enter the token, type `AWB0001`, click **Start chat**, then open **customer view**.

## Tests and eval
```bash
pytest -q
python -m eval.run_eval path/to/conversations.jsonl
```

## Against the real sandbox
The TMS contract in `app/tms.py` (`ENDPOINTS`, `normalize`, `_body`, `applied`, auth headers) is **assumed** and has not been
checked against the sandbox docs. Verify it, then set `TMS_BASE_URL` and `TMS_API_KEY`.

## Deploy
Any Docker host. Set the variables from `.env.example`, attach a persistent disk at `/data`, and run **one** instance
(locks and rate limiter are in-process).

## Design
- **Idempotency:** key per (shipment, action, payload, attempt), stored in an outbox. After a 5xx or timeout the client
  reads the shipment first and resends only if the change is absent.
- **Safety:** fixed reply templates, masked LLM input and logs, STOP stored as a phone hash, console fails closed.
- **Per brand:** `config/brands.json`.

## Limits
No voice call. Pincode check is format plus same-region, not real serviceability. SQLite holds API keys and messages
unencrypted. "Contacted" means a message was created in the web chat.
