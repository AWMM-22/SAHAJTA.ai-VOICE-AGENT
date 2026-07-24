import logging
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.lead import LeadStatus
from app.repositories.lead_repository import LeadRepository
from app.schemas.lead import ApiResponse, ErrorResponse, LeadCreate
from app.services.lead_service import LeadService

logger = logging.getLogger(__name__)

router = APIRouter()


def get_lead_service(db: Session = Depends(get_db)) -> LeadService:
    return LeadService(LeadRepository(db))


@router.post("/leads", status_code=status.HTTP_201_CREATED)
async def create_lead(
    payload: LeadCreate,
    service: LeadService = Depends(get_lead_service),
):
    lead_data = service.create_lead(phone=payload.phone)
    logger.info(f"Lead created endpoint: phone={payload.phone}")
    return {
        "success": True,
        "message": "Your callback request has been received.",
        "data": lead_data,
    }


@router.get("/leads")
async def list_leads(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    service: LeadService = Depends(get_lead_service),
):
    return service.list_leads(page=page, page_size=page_size)


@router.get("/leads/{lead_id}")
async def get_lead(
    lead_id: UUID,
    service: LeadService = Depends(get_lead_service),
):
    lead_data = service.get_lead(lead_id)
    return {
        "success": True,
        "message": "Lead retrieved successfully",
        "data": lead_data,
    }


@router.patch("/leads/{lead_id}")
async def update_lead(
    lead_id: UUID,
    payload: dict,
    service: LeadService = Depends(get_lead_service),
):
    status_val = None
    notes_val = None
    if "status" in payload:
        status_val = LeadStatus(payload["status"])
    if "notes" in payload:
        notes_val = payload["notes"]
    lead_data = service.update_lead(lead_id, status=status_val, notes=notes_val)
    return {
        "success": True,
        "message": "Lead updated successfully",
        "data": lead_data,
    }


@router.delete("/leads/{lead_id}", status_code=status.HTTP_200_OK)
async def delete_lead(
    lead_id: UUID,
    service: LeadService = Depends(get_lead_service),
):
    service.delete_lead(lead_id)
    return {
        "success": True,
        "message": "Lead deleted successfully",
    }