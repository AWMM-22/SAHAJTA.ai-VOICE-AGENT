import logging
from pathlib import Path

from app.core.config import settings
from app.core.exceptions import AppException
from app.services.voice_providers import VoiceProvider, create_voice_provider

logger = logging.getLogger(__name__)

SYSTEM_PROMPT_PATH = Path(__file__).resolve().parent.parent.parent / "prompts" / "system_prompt.txt"


class VoiceAgentService:
    def __init__(self):
        self._provider: VoiceProvider | None = None
        self._initialized = False

    def initialize(self) -> None:
        if self._initialized:
            return
        self._provider = create_voice_provider()
        self._initialized = True
        logger.info(
            f"Voice agent service initialized with provider: "
            f"{self._provider.get_provider_name()}"
        )

    def is_ready(self) -> bool:
        return self._initialized and self._provider is not None

    def _load_system_prompt(self) -> str:
        if not SYSTEM_PROMPT_PATH.exists():
            logger.warning(f"System prompt not found at {SYSTEM_PROMPT_PATH}")
            return ""
        return SYSTEM_PROMPT_PATH.read_text(encoding="utf-8").strip()

    def get_provider(self) -> VoiceProvider:
        if not self._provider:
            self.initialize()
        return self._provider

    def initiate_conversation(self, to_phone: str) -> dict:
        if not self.is_ready():
            raise AppException(
                status_code=503,
                error="Voice Agent Not Configured",
                details=f"Voice provider '{settings.voice_provider}' is not configured.",
            )

        system_prompt = self._load_system_prompt()
        provider = self.get_provider()

        session_data = provider.create_session(
            system_prompt=system_prompt,
            to_phone=to_phone,
        )
        twiml = provider.get_twiml(session_data)

        logger.info(
            f"Voice conversation initiated: provider={provider.get_provider_name()}, "
            f"phone={to_phone}"
        )
        return {
            "provider": provider.get_provider_name(),
            "session_data": session_data,
            "twiml": twiml,
        }


voice_agent_service = VoiceAgentService()