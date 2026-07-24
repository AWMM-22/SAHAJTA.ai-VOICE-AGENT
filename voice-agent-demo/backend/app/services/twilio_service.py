import logging
from uuid import UUID

from twilio.base.exceptions import TwilioRestException
from twilio.rest import Client

from app.core.config import settings
from app.core.exceptions import AppException

logger = logging.getLogger(__name__)


class TwilioService:
    def __init__(self):
        self.client = None
        self._initialized = False

    def initialize(self) -> None:
        if self._initialized:
            return
        if not settings.twilio_account_sid or not settings.twilio_auth_token:
            logger.warning("Twilio credentials not configured")
            return
        self.client = Client(settings.twilio_account_sid, settings.twilio_auth_token)
        self._initialized = True
        logger.info("Twilio client initialized")

    def is_ready(self) -> bool:
        return self._initialized and self.client is not None

    def place_call(self, to_phone: str) -> str:
        if not self.is_ready():
            raise AppException(
                status_code=503,
                error="Twilio Not Configured",
                details="Twilio credentials are missing. Please configure TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN.",
            )

        twiml_url = f"{settings.public_base_url}/twiml/voice"
        status_callback_url = f"{settings.public_base_url}/webhooks/twilio/status"

        try:
            call = self.client.calls.create(
                to=to_phone,
                from_=settings.twilio_phone_number,
                url=twiml_url,
                status_callback=status_callback_url,
                status_callback_event=[
                    "initiated",
                    "ringing",
                    "answered",
                    "completed",
                    "busy",
                    "failed",
                    "no-answer",
                    "canceled",
                ],
                status_callback_method="POST",
            )
            logger.info(
                f"Outbound call created: to={to_phone}, "
                f"call_sid={call.sid}"
            )
            return call.sid

        except TwilioRestException as e:
            logger.error(f"Twilio API error: {e}")
            raise AppException(
                status_code=502,
                error="Twilio API Error",
                details=str(e),
            )
        except Exception as e:
            logger.error(f"Unexpected Twilio error: {e}")
            raise AppException(
                status_code=500,
                error="Call Failed",
                details=str(e),
            )


twilio_service = TwilioService()