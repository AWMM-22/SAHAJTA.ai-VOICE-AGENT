# Sunrise AI Voice Agent — Where We Left Off

**Date:** August 4, 2026, ~2:00 AM

---

## TL;DR
- Pipecat bot WORKS in browser (localhost:7860) ✅
- Phone call WORKS (Twilio calls the number) ✅  
- But phone call is NOT connected to Pipecat bot ❌
- Root cause: **localtunnel keeps dying** — can't maintain a public WebSocket URL for Twilio

---

## What's Running Right Now

| Service | Port | Status | Notes |
|---------|------|--------|-------|
| Frontend (React) | 5173 | Should be running | `http://localhost:5173` |
| Backend (FastAPI) | 8000 | Running (PID 4128) | `http://localhost:8000` |
| Pipecat Bot | 7860 | Running (PID 17672) | `http://localhost:7860` |
| localtunnel (8000) | — | DEAD | Needs restart |
| localtunnel (7860) | — | DEAD | Needs restart |

**Note:** All localtunnel processes died. You'll need to restart them.

---

## The Problem (Explained Simply)

When user enters phone number on frontend:
1. Frontend calls `POST /api/leads` → Creates lead ✅
2. Frontend calls `POST /api/calls` → Twilio calls the phone ✅
3. Twilio fetches TwiML from `PUBLIC_BASE_URL/twiml/voice` ✅
4. TwiML says `<Stream url="wss://BOT_TUNNEL_URL">` ✅
5. **Twilio tries to connect via WebSocket to the bot** ❌ FAILS

**Why it fails:** The WebSocket URL in TwiML points to a localtunnel URL that is DEAD. Twilio can't reach the Pipecat bot.

---

## What Was Fixed Today

1. ✅ Created `PipecatSarvamProvider` in `voice_providers.py`
2. ✅ Configured all Sarvam models correctly (STT/LLM/TTS each need different model)
3. ✅ Fixed TTS speaker (`anushka` works with `bulbul:v2`)
4. ✅ Frontend now calls `POST /api/calls` after creating lead
5. ✅ Backend generates TwiML with correct WebSocket URL format
6. ✅ Pipecat bot works in browser playground
7. ✅ Phone call IS being initiated by Twilio

---

## What Still Needs Fixing

### Priority 1: Tunnel Reliability (BLOCKER)
The Pipecat bot needs a **public WebSocket URL** for Twilio to connect to. Options:

**Option A: Fix localtunnel**
```powershell
# From voice-agent-demo/backend/ directory:
lt --port 8000
# Copy the URL, update PUBLIC_BASE_URL in .env

# From voice-agent-demo/voice-agent-pipecat/server/ directory:
lt --port 7860
# Copy the URL, update PIPECAT_WS_URL in .env (change http to wss)

# Then restart both backend and bot
```

**Option B: Use ngrok (if Defender allows)**
```powershell
ngrok http 8000
ngrok http 7860
```

**Option C: Use cloudflare tunnel**
```powershell
winget install cloudflare.cloudflared
cloudflared tunnel --url http://localhost:8000
cloudflared tunnel --url http://localhost:7860
```

**Option D: Deploy to cloud (most reliable)**
- Use Pipecat Cloud, Railway, or Render
- No tunnel needed — public URL always available

### Priority 2: Verify WebSocket Works Through Tunnel
After getting a tunnel running, test:
```powershell
# Check tunnel is alive:
curl https://YOUR-BOT-TUNNEL.loca.lt

# Check TwiML has correct URL:
curl http://localhost:8000/twiml/voice

# The TwiML should show:
# <Stream url="wss://YOUR-BOT-TUNNEL.loca.lt?session_id=...">
```

### Priority 3: Test Full Phone Call Flow
1. Start all services
2. Start tunnels
3. Go to `http://localhost:5173`
4. Enter phone number
5. Answer the call
6. Bot should greet with Sunrise Interiors intro

---

## Config Files (Current State)

### `voice-agent-demo/backend/.env`
```
PUBLIC_BASE_URL= (needs tunnel URL)
PIPECAT_WS_URL= (needs wss:// tunnel URL for port 7860)
TWILIO_ACCOUNT_SID= (set)
TWILIO_PHONE_NUMBER= (set)
SARVAM_API_KEY= (set)
```

### `voice-agent-demo/voice-agent-pipecat/server/.env`
```
SARVAM_API_KEY=sk_erjftslb_EpaeYMClW61V2SygVXMIg0yM
SARVAM_STT_MODEL=saaras:v2.5
SARVAM_LLM_MODEL=sarvam-105b
SARVAM_TTS_MODEL=bulbul:v2
SARVAM_TTS_SPEAKER=anushka
PIPECAT_BASE_URL= (needs tunnel URL for port 7860)
```

---

## Important Model Rules (DO NOT CHANGE)

| Service | Model | Allowed Values |
|---------|-------|----------------|
| STT | `saaras:v2.5` | saaras:v2.5, saaras:v3, sarika:v2.5 |
| LLM | `sarvam-105b` | Only sarvam-105b |
| TTS | `bulbul:v2` | bulbul:v2, bulbul:v3, bulbul:v3-beta |

TTS speakers for bulbul:v2: `anushka`, `abhilash`, `manisha`, `vidya`, `arya`, `karun`, `hitesh`
**NEVER use:** `meera`, `priya` — they crash

---

## How to Start Everything

```powershell
# Terminal 1: Backend
Set-Location "C:\Sahajta\SAHAJTA.ai-VOICE-AGENT\voice-agent-demo\backend"
& ".\.venv\Scripts\python.exe" -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2: Pipecat Bot
Set-Location "C:\Sahajta\SAHAJTA.ai-VOICE-AGENT\voice-agent-demo\voice-agent-pipecat\server"
$env:UV_PROJECT_ENVIRONMENT = "C:\Users\Shraddha\.venvs\voice-agent-pipecat"
$env:PYTHONSAFEPATH = "1"
& "C:\Users\Shraddha\.venvs\voice-agent-pipecat\Scripts\python.exe" bot.py

# Terminal 3: localtunnel for backend (port 8000)
lt --port 8000
# Copy URL → update PUBLIC_BASE_URL in backend/.env

# Terminal 4: localtunnel for bot (port 7860)
lt --port 7860
# Copy URL → update PIPECAT_WS_URL in backend/.env (use wss:// prefix)
# Also update PIPECAT_BASE_URL in bot's .env

# Terminal 5: Frontend (if not running)
Set-Location "C:\Sahajta\SAHAJTA.ai-VOICE-AGENT\voice-agent-demo\frontend"
npm run dev
```

**IMPORTANT:** After updating .env files, restart the backend and bot processes!

---

## Key Files

| File | Purpose |
|------|---------|
| `backend/.env` | All API keys, tunnel URLs |
| `backend/app/services/voice_providers.py` | PipecatSarvamProvider (generates TwiML) |
| `backend/app/api/twiml.py` | TwiML endpoint |
| `backend/app/api/calls.py` | Initiates Twilio call |
| `voice-agent-pipecat/server/bot.py` | The actual Pipecat bot |
| `voice-agent-pipecat/server/.env` | Bot's Sarvam config |

---

## Next Session Checklist

1. [ ] Check if localtunnel is installed: `lt --version`
2. [ ] Start backend (port 8000)
3. [ ] Start Pipecat bot (port 7860)
4. [ ] Start localtunnel for port 8000 → update `.env` PUBLIC_BASE_URL
5. [ ] Start localtunnel for port 7860 → update `.env` PIPECAT_WS_URL (wss://)
6. [ ] Restart backend after .env changes
7. [ ] Test: `curl http://localhost:8000/twiml/voice` — should show wss:// tunnel URL
8. [ ] Test: Open `http://localhost:5173`, enter phone number
9. [ ] Answer call — should hear Sunrise Interiors bot
