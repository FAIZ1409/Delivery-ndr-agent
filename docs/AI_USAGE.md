# AI usage log

> Complete this file with your actual work history before submission. Do not claim a tool, prompt, generated code contribution or percentage that you did not use. This is a transparency record.

## Tools used

| Tool | Used? | What it helped with | What I personally verified or changed |
|---|---|---|---|
| ChatGPT | Fill in | List the actual tasks (for example, architecture explanation, code review, documentation drafting) | Record what you checked manually |
| Claude / Anthropic API | Fill in | If used in the application, describe the intent-classification fallback and configuration | Verify masked input, output parsing and fallback behavior |
| GitHub Copilot / other coding assistant | Fill in | Fill in only if actually used | Fill in |
| Other | Fill in | Fill in | Fill in |

## AI in the running application

The code includes an optional Anthropic API call in `ndr/app/nlu.py`. It is used as a fallback intent classifier when deterministic rules do not identify a customer's message and `ANTHROPIC_API_KEY` is configured.

- Input text is passed through the PII masking function before the external request.
- The model is asked to return one intent label in JSON.
- The model does not generate customer-facing replies.
- Fixed application templates produce customer messages.
- The application validates actions and requires customer confirmation before TMS write-back.
- If the API is unavailable or its response cannot be parsed, the code falls back to deterministic behavior.

## Where AI is not trusted to decide

- Whether a shipment mutation is authorized: explicit customer confirmation and application state control this.
- Whether a PIN is serviceable: this must be checked through the TMS serviceability API (not implemented in the current version).
- Whether a TMS write succeeded: verified through the TMS response/read-back path.
- Refunds, discounts or compensation: the application does not make these promises.
- STOP/opt-out: must be enforced by application and TMS policy, not inferred from a generative response.

## Human review

Before submitting, add concrete examples of:
1. A suggestion from an AI tool that you rejected or modified.
2. A test or edge case you added after reviewing generated code.
3. A bug or limitation you found through manual testing.
4. The approximate share of your own work that used AI assistance, if the assignment asks for it.
