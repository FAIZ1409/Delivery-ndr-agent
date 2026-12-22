# 🚚 Dellivery – AI-Powered NDR Agent

An intelligent Non-Delivery Report (NDR) resolution system that automates failed delivery management through AI-assisted customer conversations, shipment updates, and an operations dashboard.

## 📌 Project Overview

Dellivery NDR Agent is a Python-based application designed to reduce Return-to-Origin (RTO) deliveries by helping customers resolve delivery failures through an automated chat interface.

The system identifies delivery issues, interacts with customers, understands their responses, and facilitates actions such as rescheduling deliveries, updating addresses, confirming cancellations, and escalating complex cases to human agents.

## ✨ Key Features

- **AI-Assisted Conversations:** Uses rule-based intent detection with optional LLM support for handling customer messages.
- **Multilingual Support:** Supports English, Hindi, Hinglish, and Tamil.
- **Delivery Rescheduling:** Allows customers to select a preferred delivery date and time slot.
- **Address Management:** Collects and validates updated delivery addresses and PIN codes.
- **Customer Interaction:** Provides a web-based chat interface for resolving delivery issues.
- **Operations Dashboard:** Enables operations teams to monitor conversations, shipment statuses, and performance metrics.
- **Human Takeover:** Escalates complex conversations to human agents.
- **TMS Integration:** Connects with a mock Transport Management System for shipment retrieval and status updates.
- **Safety & Reliability:** Includes explicit customer confirmation, PII masking, opt-out handling, and idempotent write operations.

## 🛠️ Tech Stack

| Category | Technologies |
|---|---|
| Backend | Python, FastAPI |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite |
| AI / NLP | Rule-based NLU, Anthropic API (optional) |
| API | REST API, HTTPX |
| Server | Uvicorn |
| Testing | Pytest |
| Deployment | Docker |

## 🏗️ System Architecture

```text
       Customer / NDR Event
               |
               v
        FastAPI Backend
               |
               v
       NDR Agent Engine
               |
        Intent Detection
               |
       Rules + Optional LLM
               |
               v
      Customer Confirmation
               |
               v
       Action Validation
               |
               v
         Mock TMS API
               |
               v
       SQLite Database
               |
               v
       Operations Console
```

## 📂 Project Structure

```text
dellivery-ndr-agent/
│
├── ndr/
│   ├── app/
│   │   ├── agent.py
│   │   ├── config.py
│   │   ├── db.py
│   │   ├── main.py
│   │   ├── nlu.py
│   │   ├── pii.py
│   │   ├── service.py
│   │   ├── tms.py
│   │   ├── templates.py
│   │   └── static/
│   │       ├── chat.html
│   │       └── console.html
│   │
│   ├── config/
│   │   └── brands.json
│   │
│   ├── docs/
│   ├── eval/
│   ├── tests/
│   ├── mock_tms.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── README.md
│
└── README.md
```

## ⚙️ Installation & Setup

### Prerequisites

- Python 3.10 or above
- Git
- VS Code or any Python IDE

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd dellivery-ndr-agent/ndr
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the Mock TMS Server

Open a separate terminal inside the `ndr` directory:

```bash
python -m uvicorn mock_tms:app --port 9000
```

### 5. Start the Main Application

Open another terminal inside the same directory:

```powershell
$env:CONSOLE_TOKEN="faiz123"
$env:ENABLE_EVAL_HOOKS="true"
python -m uvicorn app.main:app --port 8000 --reload
```

## 🌐 Access the Application

Once both servers are running:

| Component | Local URL |
|---|---|
| Operations Console | http://localhost:8000/console |
| Customer Chat | http://localhost:8000/chat/{conversation_id} |
| API Documentation | http://localhost:8000/docs |
| Mock TMS API | http://localhost:9000 |

**Demo Instructions:**

1. Open the Operations Console.
2. Enter the console token: `faiz123`.
3. Enter a sample AWB number: `AWB0001`.
4. Click **Start Chat**.
5. Open the Customer View.
6. Interact with the agent to resolve the delivery issue.

Sample AWB numbers are available from `AWB0001` to `AWB0250` in the mock TMS.

## 🔑 Environment Configuration

The application supports the following environment variables:

| Variable | Description |
|---|---|
| `CONSOLE_TOKEN` | Authentication token for the operations console |
| `ENABLE_EVAL_HOOKS` | Enables evaluation endpoints |
| `TMS_BASE_URL` | TMS API base URL |
| `TMS_API_KEY` | TMS authentication key |
| `ANTHROPIC_API_KEY` | Optional LLM API key |
| `REMINDER_MINUTES` | Customer reminder interval |
| `POLL_SECONDS` | TMS polling interval; 0 disables polling |

Refer to `.env.example` for the configuration template.

## 🧪 Testing

Run the test suite:

```bash
pytest -q
```

The tests cover:

- Multilingual delivery rescheduling.
- Customer confirmation before TMS updates.
- Address and PIN code validation.
- RTO confirmation.
- Customer opt-out handling.
- API authentication.
- Retry handling and idempotent writes.
- Personally identifiable information masking.

## 🐳 Docker Deployment

Build the Docker image:

```bash
docker build -t dellivery-ndr .
```

Run the container:

```bash
docker run -p 8000:8000 -v ndr-data:/data -e CONSOLE_TOKEN=faiz123 dellivery-ndr
```

The mock TMS must also be accessible separately when using the local mock setup.

## ⚠️ Current Limitations

- The current customer interaction is web-chat based; voice calling is not implemented.
- The mock TMS is intended for local development and testing.
- Real TMS integration requires verification of the external API contract and credentials.
- SQLite currently stores application data without database-level encryption.
- PIN code validation is basic and does not guarantee actual delivery serviceability.

## 🚀 Future Enhancements

- Voice-based customer interaction.
- WhatsApp integration.
- Advanced multilingual NLP capabilities.
- Real-time shipment tracking.
- Enhanced analytics and reporting.
- Production-ready database and authentication.
- Improved delivery success prediction.

## 👨‍💻 Author

**Mohammed Faiz Y**

Full Stack Developer | AI & Backend Development

---

*Dellivery NDR Agent – Making failed deliveries easier to resolve through intelligent automation.*
