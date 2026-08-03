# Sunrise AI Voice Agent — Status & Issues

## Architecture

```
Frontend (React, :5173) → Backend (FastAPI, :8000) → Twilio API → Phone Call
                                                              ↓
                                              Pipecat Bot (localhost:7860)
                                              └── Sarvam AI (STT + LLM + TTS)
```

## What's Working

| Component | Status | Details |
|-----------|--------|---------|
| Pipecat Bot | ✅ Working | `http://localhost:7860` — full voice conversation works |
| Sarvam STT | ✅ Working | `saaras:v2.5` — transcribes audio to text |
| Sarvam LLM | ✅ Working | `sarvam-105b` — generates responses |
| Sarvam TTS | ✅ Working | `bulbul:v2`, speaker `anushka` — speaks responses |
| FastAPI Backend | ✅ Running | `http://localhost:8000/health` responds OK |
| Frontend | ✅ Running | `http://localhost:5173` |
| ngrok替代方案 | ✅ Running | `localtunnel` — port 8000: `swift-actors-stop.loca.lt`, port 7860: `khaki-horses-attend.loca.lt` |

## What's NOT Working

### 1. Phone Calls from Frontend (CRITICAL — ROOT CAUSE FOUND)
- **Problem:** User enters phone number on frontend → no call received
- **Root Cause:** Frontend only calls `POST /api/leads` (creates lead in DB) but **never calls `POST /api/calls`** (which actually initiates the Twilio phone call)
- **The two-step flow is broken:**
  - Step 1: Frontend → `POST /api/leads` → ✅ Creates lead (status: PENDING)
  - Step 2: Frontend → `POST /api/calls` → ❌ **NEVER CALLED** — this is the missing piece
- **Backend `POST /api/calls` exists** at `backend/app/api/calls.py:22` and correctly calls Twilio
- **Fix needed:** After creating lead, frontend must call `POST /api/calls` with the `lead_id`

### 2. Backend-Twilio-Pipecat Pipeline
- **Problem:** Even when backend is up, the phone call pipeline isn't verified
- **Flow needed:**
  1. Frontend calls `POST /api/leads` with phone number
  2. Backend initiates Twilio outbound call
  3. Twilio connects to `/twiml/voice` endpoint
  4. TwiML redirects to Pipecat bot WebSocket
  5. Pipecat bot handles the conversation
- **Missing verification:** Steps 2-5 haven't been tested end-to-end

### 3. Twilio Webhook Configuration
- **Problem:** User may not have set up the Twilio webhook
- **Required:** Set webhook URL to `https://swift-actors-stop.loca.lt/twiml/voice`
- **Or:** Configure in Twilio console for the phone number

### 4. localtunnel + WebSocket Compatibility
- **Problem:** localtunnel may not properly support WebSocket connections needed by Twilio `<Stream>`
- **Impact:** Even if webhook is set, the real-time audio streaming might fail
- **Workaround needed:** May need to find alternative tunneling solution

## Model Configuration (IMPORTANT — Do NOT Change)

Each Sarvam service requires a SPECIFIC model — they are NOT interchangeable:

| Service | Required Model | Allowed Values |
|---------|---------------|----------------|
| STT | `saaras:v2.5` | `saaras:v2.5`, `saaras:v3`, `sarika:v2.5` |
| LLM | `sarvam-105b` | Only `sarvam-105b` allowed |
| TTS | `bulbul:v2` | `bulbul:v2`, `bulbul:v3`, `bulbul:v3-beta` |

TTS Speaker (bulbul:v2): `anushka`, `abhilash`, `manisha`, `vidya`, `arya`, `karun`, `hitesh`
**Do NOT use:** `meera`, `priya` — they crash with bulbul:v2

## Services Running

| Service | Port | URL | Process |
|---------|------|-----|---------|
| Frontend (React) | 5173 | http://localhost:5173 | npm/vite |
| Backend (FastAPI) | 8000 | http://localhost:8000 | uvicorn |
| Pipecat Bot | 7860 | http://localhost:7860 | python bot.py |
| localtunnel (8000) | — | https://swift-actors-stop.loca.lt | npm |
| localtunnel (7860) | — | https://khaki-horses-attend.loca.lt | npm |

## Quick Commands to Start Services

```powershell
# Backend (from backend/ dir)
Set-Location "C:\Sahajta\SAHAJTA.ai-VOICE-AGENT\voice-agent-demo\backend"
& ".\.venv\Scripts\python.exe" -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Pipecat Bot (from voice-agent-pipecat/server/ dir)
Set-Location "C:\Sahajta\SAHAJTA.ai-VOICE-AGENT\voice-agent-demo\voice-agent-pipecat\server"
$env:UV_PROJECT_ENVIRONMENT = "C:\Users\Shraddha\.venvs\voice-agent-pipecat"
$env:PYTHONSAFEPATH = "1"
& "C:\Users\Shraddha\.venvs\voice-agent-pipecat\Scripts\python.exe" bot.py
```

## Environment Variables

Backend `.env` (`voice-agent-demo/backend/.env`):
- `TWILIO_ACCOUNT_SID` = (set)
- `TWILIO_AUTH_TOKEN` = (set)
- `TWILIO_PHONE_NUMBER` = (set)
- `SARVAM_API_KEY` = (set)

Pipecat `.env` (`voice-agent-pipecat/server/.env`):
- `SARVAM_API_KEY` = `sk_erjftslb_EpaeYMClW61V2SygVXMIg0yM`
- `SARVAM_STT_MODEL` = `saaras:v2.5`
- `SARVAM_LLM_MODEL` = `sarvam-105b`
- `SARVAM_TTS_MODEL` = `bulbul:v2`
- `SARVAM_TTS_SPEAKER` = `anushka`
- `PIPECAT_BASE_URL` = `https://khaki-horses-attend.loca.lt`

## Next Steps to Fix Phone Calls

1. **Fix frontend:** After `POST /api/leads` succeeds, call `POST /api/calls` with the returned `lead_id`
2. **Verify Twilio webhook** is set to `https://swift-actors-stop.loca.lt/twiml/voice`
3. **End-to-end test** with real phone number
