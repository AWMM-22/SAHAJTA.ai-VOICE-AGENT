@echo off
echo ========================================
echo  Pipecat + Sarvam AI Voice Agent Setup
echo ========================================
echo.

echo [1/5] Installing uv package manager...
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
echo.

echo [2/5] Installing Pipecat CLI...
uv tool install "pipecat-ai[cli]"
echo.

echo [3/5] Creating Pipecat project...
pipecat init voice-agent-pipecat -t smallwebrtc -t twilio -m cascade --stt sarvam_stt --llm sarvam_llm --tts sarvam_tts
echo.

echo [4/5] Setting up environment...
cd voice-agent-pipecat\server
uv sync
echo.

echo [5/5] Setup complete!
echo.
echo IMPORTANT: Before running the bot, set the venv path (Windows only):
echo   $env:UV_PROJECT_ENVIRONMENT = "C:\Users\YourUsername\.venvs\voice-agent-pipecat"
echo.
echo Then add your Sarvam API key to server\.env:
echo   SARVAM_API_KEY=your_key_here
echo.
echo Get your API key at: https://dashboard.sarvam.ai
echo.
echo To run the bot:
echo   cd voice-agent-pipecat\server
echo   uv run bot.py -t webrtc
echo.
echo For Twilio:
echo   1. Start ngrok: ngrok http 7860
echo   2. Run bot: uv run bot.py -t twilio -x your.ngrok.io
echo   3. Configure Twilio webhook to point to ngrok URL
echo.
pause
