import logging

from fastapi import APIRouter
from fastapi.responses import PlainTextResponse

from app.core.config import settings
from app.services.voice_agent_service import voice_agent_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/twiml/voice", response_class=PlainTextResponse)
async def twiml_voice():
    logger.info("TwiML voice endpoint called")
    return PlainTextResponse(
        content=_get_twiml_response(),
        media_type="text/xml",
    )


def _get_twiml_response() -> str:
    voice_provider = settings.voice_provider.lower() if settings.voice_provider else ""

    if voice_provider in ("elevenlabs", "vapi") and voice_agent_service.is_ready():
        try:
            # When the call is already configured through /api/calls, the
            # TwiML is generated per-call. This endpoint serves as a fallback
            # to return a basic TwiML that connects to the provider or a
            # placeholder message if the agent is not configured.
            provider = voice_agent_service.get_provider()
            session = provider.create_session(
                system_prompt=_load_prompt_fallback(),
                to_phone="",
            )
            twiml = provider.get_twiml(session)
            logger.info(f"Generated dynamic TwiML via {provider.get_provider_name()}")
            return twiml
        except Exception as e:
            logger.warning(f"Could not generate dynamic TwiML, using fallback: {e}")

    return _fallback_twiml()


def _load_prompt_fallback() -> str:
    from pathlib import Path
    path = Path(__file__).resolve().parent.parent.parent / "prompts" / "system_prompt.txt"
    if path.exists():
        return path.read_text(encoding="utf-8").strip()
    return ""


def _fallback_twiml() -> str:
    return """<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Say voice="alice" language="en-IN">
        Thank you for your interest in Sunrise Interiors. Our AI assistant is being connected. Please hold a moment.
    </Say>
    <Pause length="2"/>
    <Redirect>/twiml/voice</Redirect>
</Response>"""