import logging
from datetime import datetime, timedelta, timezone
from typing import Optional
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.lead import CallStatus, ConversationStatus, Lead, LeadStatus

logger = logging.getLogger(__name__)


class LeadRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, phone_number: str, source: str = "website") -> Lead:
        now = datetime.now(timezone.utc)
        lead = Lead(
            phone_number=phone_number,
            status=LeadStatus.PENDING,
            source=source,
            created_at=now,
            updated_at=now,
            last_requested_at=now,
        )
        self.db.add(lead)
        self.db.commit()
        self.db.refresh(lead)
        logger.info(f"Lead created: id={lead.id}, phone={phone_number}")
        return lead

    def find_recent_by_phone(
        self, phone_number: str, minutes: int = 10
    ) -> Lead | None:
        cutoff = datetime.now(timezone.utc) - timedelta(minutes=minutes)
        return (
            self.db.query(Lead)
            .filter(
                Lead.phone_number == phone_number,
                Lead.created_at >= cutoff,
            )
            .order_by(Lead.created_at.desc())
            .first()
        )

    def get_by_id(self, lead_id: UUID) -> Lead | None:
        return self.db.query(Lead).filter(Lead.id == lead_id).first()

    def get_all(
        self, page: int = 1, page_size: int = 10
    ) -> tuple[list[Lead], int]:
        query = self.db.query(Lead).order_by(Lead.created_at.desc())
        total = query.count()
        leads = query.offset((page - 1) * page_size).limit(page_size).all()
        return leads, total

    def update(
        self, lead_id: UUID, status: LeadStatus | None, notes: str | None
    ) -> Lead | None:
        lead = self.get_by_id(lead_id)
        if not lead:
            return None
        if status:
            lead.status = status
        if notes is not None:
            lead.notes = notes
        lead.updated_at = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(lead)
        logger.info(f"Lead updated: id={lead_id}, status={status}")
        return lead

    def delete(self, lead_id: UUID) -> bool:
        lead = self.get_by_id(lead_id)
        if not lead:
            return False
        self.db.delete(lead)
        self.db.commit()
        logger.info(f"Lead deleted: id={lead_id}")
        return True

    def update_call_sid(self, lead_id: UUID, call_sid: str) -> Lead | None:
        lead = self.get_by_id(lead_id)
        if not lead:
            return None
        lead.call_sid = call_sid
        lead.call_status = CallStatus.INITIATED
        lead.status = LeadStatus.PROCESSING
        lead.call_started_at = datetime.now(timezone.utc)
        lead.updated_at = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(lead)
        logger.info(f"Call SID updated: lead={lead_id}, call_sid={call_sid}")
        return lead

    def update_call_status(
        self,
        call_sid: str,
        twilio_call_status: str,
        call_duration: Optional[int] = None,
    ) -> Lead | None:
        lead = self.db.query(Lead).filter(Lead.call_sid == call_sid).first()
        if not lead:
            logger.warning(f"Lead not found for call_sid={call_sid}")
            return None

        status_map = {
            "initiated": CallStatus.INITIATED,
            "ringing": CallStatus.RINGING,
            "in-progress": CallStatus.IN_PROGRESS,
            "completed": CallStatus.COMPLETED,
            "busy": CallStatus.BUSY,
            "failed": CallStatus.FAILED,
            "no-answer": CallStatus.NO_ANSWER,
            "canceled": CallStatus.CANCELED,
        }

        new_call_status = status_map.get(twilio_call_status)
        if new_call_status:
            lead.call_status = new_call_status

        now = datetime.now(timezone.utc)
        lead.updated_at = now

        if twilio_call_status in ("completed", "busy", "failed", "no-answer", "canceled"):
            lead.call_ended_at = now
            if call_duration is not None:
                lead.call_duration = call_duration

        if new_call_status == CallStatus.COMPLETED:
            lead.status = LeadStatus.COMPLETED
        elif new_call_status in (
            CallStatus.FAILED, CallStatus.BUSY, CallStatus.NO_ANSWER, CallStatus.CANCELED
        ):
            lead.status = LeadStatus.FAILED

        if new_call_status == CallStatus.IN_PROGRESS:
            lead.call_started_at = now

        self.db.commit()
        self.db.refresh(lead)
        logger.info(
            f"Call status updated: call_sid={call_sid}, "
            f"status={twilio_call_status}, duration={call_duration}"
        )
        return lead

    def update_call_error(self, lead_id: UUID, error_message: str) -> Lead | None:
        lead = self.get_by_id(lead_id)
        if not lead:
            return None
        lead.error_message = error_message
        lead.call_status = CallStatus.FAILED
        lead.status = LeadStatus.FAILED
        lead.updated_at = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(lead)
        logger.info(f"Call error recorded: lead={lead_id}, error={error_message}")
        return lead

    def update_conversation_start(
        self, lead_id: UUID, voice_provider: str, conversation_id: str
    ) -> Lead | None:
        lead = self.get_by_id(lead_id)
        if not lead:
            return None
        now = datetime.now(timezone.utc)
        lead.conversation_status = ConversationStatus.IN_PROGRESS
        lead.conversation_started_at = now
        lead.voice_provider = voice_provider
        lead.conversation_id = conversation_id
        lead.updated_at = now
        self.db.commit()
        self.db.refresh(lead)
        logger.info(
            f"Conversation started: lead={lead_id}, "
            f"provider={voice_provider}, conversation_id={conversation_id}"
        )
        return lead

    def update_conversation_end(
        self, lead_id: UUID, language_detected: str = ""
    ) -> Lead | None:
        lead = self.get_by_id(lead_id)
        if not lead:
            return None
        now = datetime.now(timezone.utc)
        lead.conversation_status = ConversationStatus.COMPLETED
        lead.conversation_ended_at = now
        lead.status = LeadStatus.COMPLETED
        lead.call_status = CallStatus.COMPLETED
        lead.call_ended_at = now
        if language_detected:
            lead.language_detected = language_detected
        lead.updated_at = now
        self.db.commit()
        self.db.refresh(lead)
        logger.info(
            f"Conversation ended: lead={lead_id}, language={language_detected}"
        )
        return lead

    def update_conversation_failed(
        self, lead_id: UUID, error_message: str
    ) -> Lead | None:
        lead = self.get_by_id(lead_id)
        if not lead:
            return None
        now = datetime.now(timezone.utc)
        lead.conversation_status = ConversationStatus.FAILED
        lead.conversation_ended_at = now
        lead.status = LeadStatus.FAILED
        lead.call_status = CallStatus.FAILED
        lead.error_message = error_message
        lead.updated_at = now
        self.db.commit()
        self.db.refresh(lead)
        logger.info(
            f"Conversation failed: lead={lead_id}, error={error_message}"
        )
        return lead