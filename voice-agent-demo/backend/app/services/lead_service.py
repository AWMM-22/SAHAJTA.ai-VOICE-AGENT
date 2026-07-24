import logging
from uuid import UUID

from app.core.exceptions import AppException
from app.models.lead import LeadStatus
from app.repositories.lead_repository import LeadRepository
from app.core.config import settings

logger = logging.getLogger(__name__)


class LeadService:
    def __init__(self, repository: LeadRepository):
        self.repository = repository

    def create_lead(self, phone: str, source: str = "website") -> dict:
        duplicate = self.repository.find_recent_by_phone(
            phone, minutes=settings.duplicate_window_minutes
        )
        if duplicate:
            logger.warning(f"Duplicate lead detected: phone={phone}")
            raise AppException(
                status_code=409,
                error="Duplicate Request",
                details="Callback already requested recently.",
            )

        lead = self.repository.create(phone_number=phone, source=source)
        logger.info(f"Lead created successfully: id={lead.id}")
        return {
            "id": str(lead.id),
            "phone_number": lead.phone_number,
            "status": lead.status.value,
            "source": lead.source,
            "notes": lead.notes,
            "created_at": lead.created_at.isoformat(),
            "updated_at": lead.updated_at.isoformat(),
            "last_requested_at": lead.last_requested_at.isoformat(),
        }

    def get_lead(self, lead_id: UUID) -> dict:
        lead = self.repository.get_by_id(lead_id)
        if not lead:
            raise AppException(
                status_code=404,
                error="Not Found",
                details="Lead not found.",
            )
        return {
            "id": str(lead.id),
            "phone_number": lead.phone_number,
            "status": lead.status.value,
            "source": lead.source,
            "notes": lead.notes,
            "created_at": lead.created_at.isoformat(),
            "updated_at": lead.updated_at.isoformat(),
            "last_requested_at": lead.last_requested_at.isoformat(),
        }

    def list_leads(self, page: int = 1, page_size: int = 10) -> dict:
        leads, total = self.repository.get_all(page=page, page_size=page_size)
        return {
            "success": True,
            "message": "Leads retrieved successfully",
            "data": [
                {
                    "id": str(lead.id),
                    "phone_number": lead.phone_number,
                    "status": lead.status.value,
                    "source": lead.source,
                    "notes": lead.notes,
                    "created_at": lead.created_at.isoformat(),
                    "updated_at": lead.updated_at.isoformat(),
                    "last_requested_at": lead.last_requested_at.isoformat(),
                }
                for lead in leads
            ],
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    def update_lead(
        self, lead_id: UUID, status: LeadStatus | None, notes: str | None
    ) -> dict:
        lead = self.repository.update(lead_id, status=status, notes=notes)
        if not lead:
            raise AppException(
                status_code=404,
                error="Not Found",
                details="Lead not found.",
            )
        logger.info(f"Lead updated: id={lead_id}")
        return {
            "id": str(lead.id),
            "phone_number": lead.phone_number,
            "status": lead.status.value,
            "source": lead.source,
            "notes": lead.notes,
            "created_at": lead.created_at.isoformat(),
            "updated_at": lead.updated_at.isoformat(),
            "last_requested_at": lead.last_requested_at.isoformat(),
        }

    def delete_lead(self, lead_id: UUID) -> None:
        deleted = self.repository.delete(lead_id)
        if not deleted:
            raise AppException(
                status_code=404,
                error="Not Found",
                details="Lead not found.",
            )
        logger.info(f"Lead deleted: id={lead_id}")