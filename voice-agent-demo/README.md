# Sunrise AI - Voice Agent

AI-powered voice calling application. Visitors enter their phone number and receive an intelligent AI phone call.

> **Current Phase: Phase 4** — AI Voice Agent with Pipecat framework + Sarvam AI for multilingual support (English/Hindi/Hinglish), interruption handling, and open-source voice platform integration.

---

## Tech Stack

### Frontend
- **React** 18 — UI library
- **Vite** 5 — Build tool
- **TypeScript** — Type safety
- **Tailwind CSS** 3 — Utility-first styling
- **React Router** 6 — Client-side routing
- **Axios** — HTTP client

### Backend
- **FastAPI** — Python web framework
- **Python** 3.12+
- **Uvicorn** — ASGI server
- **SQLAlchemy** — ORM
- **SQLite** — Database
- **Alembic** — Migrations
- **Pydantic** — Data validation
- **Twilio** — Outbound calling SDK
- **Pipecat** — Open-source voice AI framework (by Daily, BSD licensed)
- **Sarvam AI** — Multilingual STT, LLM, TTS (Indian languages optimized)

---

## Folder Structure

```
voice-agent-demo/
├── frontend/
│   ├── src/
│   │   ├── components/     # Reusable UI components
│   │   ├── pages/          # Page-level components
│   │   ├── services/       # API abstraction layer
│   │   ├── hooks/          # Custom React hooks
│   │   ├── layouts/        # Layout components
│   │   ├── types/          # TypeScript type definitions
│   │   ├── App.tsx         # Root component
│   │   └── main.tsx        # Entry point
│   ├── package.json
│   └── ...
├── backend/
│   ├── app/
│   │   ├── api/            # Route handlers (leads, calls, twiml, webhooks)
│   │   ├── core/           # Config, logging, exceptions
│   │   ├── database/       # SQLAlchemy engine, session, Base
│   │   ├── models/         # Lead model (status, call, conversation fields)
│   │   ├── repositories/   # Database query layer
│   │   ├── schemas/        # Pydantic request/response schemas
│   │   ├── services/       # Business logic (lead, twilio, voice agent, providers)
│   │   └── main.py         # Application entry point
│   ├── alembic/            # Migration scripts
│   ├── prompts/            # AI system prompts (system_prompt.txt)
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── README.md
└── .gitignore
```

---

## Installation

### Prerequisites
- Node.js 18+
- Python 3.12+
- Git
- Twilio account ([sign up free](https://www.twilio.com/try-twilio))
- Sarvam AI API key ([get free trial](https://dashboard.sarvam.ai))

### Frontend Setup

```bash
cd frontend
npm install
```

### Backend Setup

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### Apply Database Migrations

```bash
cd backend
.venv\Scripts\alembic upgrade head
```

### Pipecat Setup (Open Source Voice Agent)

#### Step 1 — Install uv (Python package manager)

Windows:
```powershell -c "irm https://astral.sh/uv/install.ps1 | iex"```

Mac/Linux:
```curl -LsSf https://astral.sh/uv/install.sh | sh```

#### Step 2 — Install Pipecat CLI
```uv tool install "pipecat-ai[cli]"```

#### Step 3 — Create Pipecat Project
```pipecat init my-voice-agent -t smallwebrtc -t twilio -m cascade --stt sarvam_stt --llm sarvam_llm --tts sarvam_tts```

#### Step 4 — Windows Only: Fix venv Path
```$env:UV_PROJECT_ENVIRONMENT = "C:\Users\<your-username>\.venvs\my-voice-agent"```

#### Step 5 — Install Dependencies
```cd my-voice-agent/server```
```uv sync```

#### Step 6 — Configure Sarvam API Key
Create `server/.env` file:
```SARVAM_API_KEY=your_key_here```

Get your API key at: https://dashboard.sarvam.ai

---

## Running the Application

### Start Backend

```bash
cd backend
.venv\Scripts\activate
uvicorn app.main:app --reload --port 8000
```

Backend runs at `http://localhost:8000`

### Start Frontend

```bash
cd frontend
npm run dev
```

Frontend runs at `http://localhost:5173`

### Start Pipecat Voice Agent

```bash
cd my-voice-agent/server
uv run bot.py -t webrtc
```

Bot runs at `http://localhost:7860` — Open in browser, click Connect, allow mic, and talk!

### For Phone Calls (Twilio)

1. Start ngrok: `ngrok http 7860`
2. Run bot: `uv run bot.py -t twilio -x your.ngrok.io`
3. Configure Twilio console webhook to point to ngrok URL

---

## Twilio Setup

### 1. Create a Twilio Account
Sign up at [https://www.twilio.com/try-twilio](https://www.twilio.com/try-twilio)

### 2. Get Your Credentials
- **Account SID** — Found in the Twilio Console dashboard
- **Auth Token** — Found in the Twilio Console dashboard
- **Phone Number** — Purchase a phone number in the Twilio Console

### 3. Configure Environment Variables

Copy `.env.example` to `.env` and fill in your Twilio credentials:

```env
TWILIO_ACCOUNT_SID=your_account_sid_here
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_PHONE_NUMBER=+1xxxxxxxxxx
```

### 4. Expose Local Server with ngrok

Twilio needs a publicly accessible URL to send webhook callbacks.

```bash
ngrok http 8000
```

Copy the ngrok HTTPS URL (e.g., `https://abc123.ngrok.io`) and set:

```env
PUBLIC_BASE_URL=https://abc123.ngrok.io
```

### 5. Verify Your Twilio Phone Number (Trial Accounts)

Trial accounts can only call **verified numbers**. Add your personal phone number at:
[https://console.twilio.com/us1/account/develop/phone-tools/verified-calls](https://console.twilio.com/us1/account/develop/phone-tools/verified-calls)

---

## API Endpoints

### Health & Status

| Method | Endpoint     | Description          |
|--------|-------------|----------------------|
| GET    | `/`         | Root status check    |
| GET    | `/health`   | Health check         |

### Lead Management

| Method  | Endpoint              | Description           |
|---------|----------------------|-----------------------|
| POST    | `/api/leads`         | Create a new lead     |
| GET     | `/api/leads`         | List leads (paginated)|
| GET     | `/api/leads/{id}`    | Get single lead       |
| PATCH   | `/api/leads/{id}`    | Update lead status    |
| DELETE  | `/api/leads/{id}`    | Delete a lead         |

### Call Management

| Method  | Endpoint              | Description                   |
|---------|----------------------|-------------------------------|
| POST    | `/api/calls`         | Initiate outbound call        |

### Twilio Endpoints

| Method  | Endpoint                    | Description                    |
|---------|----------------------------|--------------------------------|
| GET     | `/twiml/voice`             | TwiML voice instructions       |
| POST    | `/webhooks/twilio/status`  | Twilio call status webhook     |

---

### POST /api/calls

Initiates an outbound phone call to a lead.

**Request:**
```json
{
  "lead_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Response:**
```json
{
  "success": true,
  "call_sid": "CAxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
  "status": "CALL_INITIATED"
}
```

### GET /twiml/voice

Returns TwiML that plays a static message and hangs up.

**Response (XML):**
```xml
<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Say voice="alice" language="en-IN">
        Hello. Thank you for your interest in Sunrise Interiors. Our AI assistant will be available shortly. Have a wonderful day.
    </Say>
    <Hangup/>
</Response>
```

---

## Call Flow

```
Visitor submits phone number
        │
        ▼
Lead created (status=PENDING, call_status=NOT_STARTED)
        │
        ▼
POST /api/calls with lead_id
        │
        ├─ Verify lead exists & status is PENDING
        ├─ Place call via Twilio API
        ├─ Store call_sid, set status=PROCESSING, call_status=INITIATED
        │
        ▼
Twilio → GET /twiml/voice → plays static message → hangs up
        │
        ▼
Twilio → POST /webhooks/twilio/status → updates database
        │
        ├─ initiated → call_status=INITIATED
        ├─ ringing  → call_status=RINGING
        ├─ answered → call_status=IN_PROGRESS, status=PROCESSING
        ├─ completed→ call_status=COMPLETED, status=COMPLETED, stores duration
        ├─ busy     → call_status=BUSY, status=FAILED
        ├─ failed   → call_status=FAILED, status=FAILED
        ├─ no-answer→ call_status=NO_ANSWER, status=FAILED
        └─ canceled → call_status=CANCELED, status=FAILED
```

---

## Lead Status Lifecycle

```
PENDING → PROCESSING → COMPLETED
                        FAILED (busy, failed, no-answer, canceled)
```

## Call Status Lifecycle

```
NOT_STARTED → INITIATED → RINGING → IN_PROGRESS → COMPLETED
                                                    BUSY
                                                    FAILED
                                                    NO_ANSWER
                                                    CANCELED
```

---

## Database

The `Lead` model includes all fields for call tracking and conversation tracking:

| Field                  | Type     | Description                                |
|------------------------|----------|--------------------------------------------|
| id                     | UUID     | Primary key                                |
| phone_number           | String   | Indian phone number (+91 format)           |
| status                 | Enum     | PENDING / PROCESSING / COMPLETED / FAILED |
| source                 | String   | Lead source (default: "website")           |
| notes                  | Text     | Additional notes                           |
| created_at             | DateTime | Auto-set on creation                       |
| updated_at             | DateTime | Auto-updated                               |
| last_requested_at      | DateTime | Last callback request time                 |
| call_sid               | String   | Twilio Call SID                            |
| call_status            | Enum     | Call status (9 states)                     |
| call_started_at        | DateTime | When call was initiated                    |
| call_ended_at          | DateTime | When call ended                            |
| call_duration          | Integer  | Call duration in seconds                   |
| error_message          | Text     | Error details if call failed               |
| conversation_status    | Enum     | NOT_STARTED / IN_PROGRESS / COMPLETED / FAILED |
| conversation_started_at| DateTime | When AI conversation began                 |
| conversation_ended_at  | DateTime | When AI conversation ended                 |
| language_detected      | String   | Language detected during conversation      |
| voice_provider         | String   | Which provider handled the conversation    |
| conversation_id        | String   | Provider-side conversation identifier      |

---

## Environment Variables

### Backend (.env)

| Variable                  | Default                      | Description                          |
|--------------------------|------------------------------|--------------------------------------|
| `FRONTEND_URL`           | `http://localhost:5173`      | CORS allowed origin                  |
| `API_PORT`               | `8000`                       | Server port                          |
| `HOST`                   | `0.0.0.0`                   | Server host                          |
| `DEBUG`                  | `true`                       | Debug mode                           |
| `DATABASE_URL`           | `sqlite:///./sunrise_ai.db` | SQLite database path                 |
| `DUPLICATE_WINDOW_MINUTES` | `10`                       | Duplicate lead detection window      |
| `TWILIO_ACCOUNT_SID`     | —                            | Twilio account identifier            |
| `TWILIO_AUTH_TOKEN`      | —                            | Twilio authentication token          |
| `TWILIO_PHONE_NUMBER`    | —                            | Twilio phone number (outbound caller ID) |
| `PUBLIC_BASE_URL`        | `http://localhost:8000`      | Public URL (use ngrok URL in dev)    |
| `VOICE_PROVIDER`         | `pipecat_sarvam`             | Voice agent provider                 |
| `SARVAM_API_KEY`         | —                            | Sarvam AI API key                    |
| `PIPECAT_WS_URL`         | `ws://localhost:8765`        | Pipecat WebSocket URL                |
| `PIPECAT_SERVER_PORT`    | `7860`                       | Pipecat bot server port              |
| `PIPECAT_LLM_MODEL`      | `sarvam-105b`                | Sarvam LLM model                     |
| `PIPECAT_REASONING_EFFORT` | `low`                      | Reasoning effort (low/medium/high)   |

### Frontend (.env)

| Variable       | Default                  | Description          |
|---------------|--------------------------|----------------------|
| `VITE_API_URL` | `http://localhost:8000`  | Backend API base URL |

---

## Trial Account Limitations

Twilio trial accounts have the following limitations:

- **Verified numbers only** — You can only call phone numbers you have verified in the Twilio Console
- **Outbound call verification** — The called party hears a verification message before the TwiML plays
- **No production use** — Trial accounts cannot be used in production
- **Upgrade required** — To remove restrictions, add a payment method and upgrade your account

To verify a number:
1. Go to [Verified Caller IDs](https://console.twilio.com/us1/account/develop/phone-tools/verified-calls)
2. Click "Add a Verified Caller ID"
3. Enter your phone number and complete verification

---

## Future Phases

- **Phase 5:** User authentication and dashboard
- **Phase 6:** Production deployment and monitoring

---

## Pipecat vs VAPI Comparison

| Feature | Pipecat (Open Source) | VAPI (Proprietary) |
|---------|----------------------|-------------------|
| **Cost** | ₹0 (framework free) | Monthly subscription |
| **Hosting** | Run on your own server | Cloud-hosted |
| **Languages** | Any (via Sarvam AI) | Limited |
| **STT/TTS/LLM** | Your choice | Locked to platform |
| **Phone Numbers** | Twilio (paid) | Twilio (paid) |
| **Latency** | Depends on your server | Optimized |
| **Customization** | Full control | Limited |

**Bottom line:** If you want to run it completely free on your laptop for testing, use Pipecat with local models (Whisper + Ollama + Kokoro). Phone number is the only paid part.

---

## License

MIT