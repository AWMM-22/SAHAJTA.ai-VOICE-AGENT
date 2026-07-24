import logging

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.repositories.lead_repository import LeadRepository

logger = logging.getLogger(__name__)

router = APIRouter()


def get_repository(db: Session = Depends(get_db)) -> LeadRepository:
    return LeadRepository(db)


@router.post("/webhooks/twilio/status")
async def twilio_status_webhook(
    request: Request,
    repo: LeadRepository = Depends(get_repository),
):
    form = await request.form()
    call_sid = form.get("CallSid", "")
    call_status = form.get("CallStatus", "")
    call_duration_raw = form.get("CallDuration")

    logger.info(
        f"Twilio webhook received: call_sid={call_sid}, "
        f"status={call_status}, duration={call_duration_raw}"
    )

    if not call_sid:
        logger.warning("Webhook missing CallSid")
        return {"success": False, "message": "Missing CallSid"}

    duration = None
    if call_duration_raw:
        try:
            duration = int(call_duration_raw)
        except (ValueError, TypeError):
            duration = None

    lead = repo.update_call_status(
        call_sid=call_sid,
        twilio_call_status=call_status or "unknown",
        call_duration=duration,
    )

    if lead:
        logger.info(
            f"Lead updated from webhook: lead={lead.id}, "
            f"call_status={lead.call_status}, lead_status={lead.status}"
        )
    else:
        logger.warning(f"No lead found for call_sid={call_sid}")

    return {"success": True}