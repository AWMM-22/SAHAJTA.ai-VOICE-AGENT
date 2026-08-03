import logging
from abc import ABC, abstractmethod
from typing import Optional

from app.core.config import settings

logger = logging.getLogger(__name__)


class VoiceProvider(ABC):
    @abstractmethod
    def create_session(self, system_prompt: str, to_phone: str) -> dict:
        pass

    @abstractmethod
    def get_twiml(self, session_data: dict) -> str:
        pass

    @abstractmethod
    def get_provider_name(self) -> str:
        pass


class PipecatSarvamProvider(VoiceProvider):
    def get_provider_name(self) -> str:
        return "pipecat_sarvam"

    def create_session(self, system_prompt: str, to_phone: str) -> dict:
        session_id = f"session_{to_phone}_{int(__import__('time').time())}"
        logger.info(f"Pipecat Sarvam session created: session_id={session_id}, phone={to_phone}")
        return {
            "session_id": session_id,
            "provider": "pipecat_sarvam",
            "system_prompt": system_prompt,
            "to_phone": to_phone,
        }

    def get_twiml(self, session_data: dict) -> str:
        ws_url = settings.pipecat_ws_url
        if not ws_url:
            raise RuntimeError("PIPECAT_WS_URL is not configured. Set it to your ngrok WebSocket URL (e.g., wss://xxx.ngrok-free.app/ws)")
        
        session_id = session_data["session_id"]
        return f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Connect>
        <Stream url="{ws_url}?session_id={session_id}">
            <Parameter name="session_id" value="{session_id}"/>
            <Parameter name="system_prompt" value="{session_data.get('system_prompt', '')}"/>
            <Parameter name="to_phone" value="{session_data.get('to_phone', '')}"/>
        </Stream>
    </Connect>
</Response>"""


class ElevenLabsProvider(VoiceProvider):
    def get_provider_name(self) -> str:
        return "elevenlabs"

    def create_session(self, system_prompt: str, to_phone: str) -> dict:
        import requests

        api_key = settings.elevenlabs_api_key
        agent_id = settings.voice_agent_id

        if not api_key:
            raise RuntimeError("ELEVENLABS_API_KEY is not configured")
        if not agent_id:
            raise RuntimeError("VOICE_AGENT_ID is not configured")

        headers = {
            "xi-api-key": api_key,
            "Content-Type": "application/json",
        }

        payload = {
            "agent_id": agent_id,
            "phone_number": to_phone,
            "dynamic_variables": {
                "system_prompt": system_prompt,
            },
        }

        if settings.voice_name:
            payload["voice"] = settings.voice_name

        response = requests.post(
            "https://api.elevenlabs.io/v1/convai/conversation",
            headers=headers,
            json=payload,
            timeout=30,
        )

        if response.status_code != 200:
            logger.error(
                f"ElevenLabs API error: {response.status_code} {response.text}"
            )
            raise RuntimeError(f"ElevenLabs API error: {response.text}")

        data = response.json()
        signed_url = data.get("signed_url", data.get("url", ""))
        conversation_id = data.get("conversation_id", "")

        if not signed_url:
            raise RuntimeError(
                "ElevenLabs did not return a signed URL"
            )

        logger.info(
            f"ElevenLabs session created: conversation_id={conversation_id}, "
            f"agent_id={agent_id}"
        )
        return {
            "signed_url": signed_url,
            "conversation_id": conversation_id,
            "provider": "elevenlabs",
        }

    def get_twiml(self, session_data: dict) -> str:
        signed_url = session_data["signed_url"]
        return f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Connect>
        <Stream url="{signed_url}">
            <Parameter name="conversation_id" value="{session_data.get('conversation_id', '')}"/>
        </Stream>
    </Connect>
</Response>"""


class VapiProvider(VoiceProvider):
    def get_provider_name(self) -> str:
        return "vapi"

    def create_session(self, system_prompt: str, to_phone: str) -> dict:
        import requests

        api_key = settings.vapi_api_key
        agent_id = settings.voice_agent_id

        if not api_key:
            raise RuntimeError("VAPI_API_KEY is not configured")
        if not agent_id:
            raise RuntimeError("VOICE_AGENT_ID is not configured")

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "assistantId": agent_id,
            "phoneNumberId": settings.vapi_phone_number_id or "",
            "customer": {
                "number": to_phone,
            },
            "assistantOverrides": {
                "model": {
                    "messages": [
                        {"role": "system", "content": system_prompt}
                    ],
                    "maxTokens": settings.max_response_tokens or 200,
                    "temperature": settings.temperature or 0.7,
                },
                "maxDurationSeconds": settings.max_call_duration or 90,
                "silenceTimeoutSeconds": 15,
                "maxMisunderstandings": 2,
            },
        }

        response = requests.post(
            "https://api.vapi.ai/call/phone",
            headers=headers,
            json=payload,
            timeout=30,
        )

        if response.status_code != 201:
            logger.error(
                f"Vapi API error: {response.status_code} {response.text}"
            )
            raise RuntimeError(f"Vapi API error: {response.text}")

        data = response.json()
        call_id = data.get("id", "")
        logger.info(
            f"Vapi session created: call_id={call_id}, agent_id={agent_id}"
        )
        return {
            "call_id": call_id,
            "provider": "vapi",
        }

    def get_twiml(self, session_data: dict) -> str:
        # Vapi provides its own Twilio integration — the call is created on their side
        # This TwiML tells Twilio to forward to Vapi's inbound number
        return f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Dial>{settings.vapi_inbound_number or ''}</Dial>
</Response>"""


def create_voice_provider() -> VoiceProvider:
    provider_name = settings.voice_provider.lower()
    if provider_name == "elevenlabs":
        return ElevenLabsProvider()
    elif provider_name == "vapi":
        return VapiProvider()
    elif provider_name == "pipecat_sarvam":
        return PipecatSarvamProvider()
    else:
        logger.warning(
            f"Unknown voice provider '{provider_name}', falling back to pipecat_sarvam"
        )
        return PipecatSarvamProvider()