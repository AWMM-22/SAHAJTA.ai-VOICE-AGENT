import logging

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.repositories.lead_repository import LeadRepository
from app.schemas.call import CallRequest
from app.services.lead_service import LeadService
from app.services.twilio_service import twilio_service
from app.services.voice_agent_service import voice_agent_service

logger = logging.getLogger(__name__)

router = APIRouter()


def get_lead_service(db: Session = Depends(get_db)) -> LeadService:
    return LeadService(LeadRepository(db))


@router.post("/calls")
async def initiate_call(
    payload: CallRequest,
    service: LeadService = Depends(get_lead_service),
):
    lead_data = service.get_lead(payload.lead_id)

    if lead_data["status"] != "PENDING":
        from app.core.exceptions import AppException
        raise AppException(
            status_code=409,
            error="Invalid Lead Status",
            details=f"Lead status is '{lead_data['status']}'. Only PENDING leads can be called.",
        )

    if not twilio_service.is_ready():
        twilio_service.initialize()
    if not voice_agent_service.is_ready():
        voice_agent_service.initialize()

    call_sid = twilio_service.place_call(lead_data["phone_number"])
    service.repository.update_call_sid(payload.lead_id, call_sid)

    try:
        conversation = voice_agent_service.initiate_conversation(
            lead_data["phone_number"]
        )
        service.repository.update_conversation_start(
            payload.lead_id,
            voice_provider=conversation["provider"],
            conversation_id=conversation["session_data"].get(
                "conversation_id",
                conversation["session_data"].get("call_id", ""),
            ),
        )
        logger.info(
            f"Voice agent conversation initiated: lead={payload.lead_id}, "
            f"provider={conversation['provider']}"
        )
    except Exception as e:
        logger.warning(
            f"Could not pre-initialize voice agent conversation: {e}. "
            "Call will still proceed with TwiML endpoint."
        )

    logger.info(f"Call initiated: lead={payload.lead_id}, call_sid={call_sid}")
    return {
        "success": True,
        "call_sid": call_sid,
        "status": "CALL_INITIATED",
    }