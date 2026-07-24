import re
from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from app.models.lead import LeadStatus


def normalize_phone(v: str) -> str:
    cleaned = re.sub(r"[\s\-\(\)\.]", "", v)
    if cleaned.startswith("+"):
        return cleaned
    if cleaned.startswith("91") and len(cleaned) == 12:
        return f"+{cleaned}"
    if len(cleaned) == 10:
        return f"+91{cleaned}"
    raise ValueError("Invalid Indian phone number format")


class LeadCreate(BaseModel):
    phone: str = Field(..., description="Indian phone number")

    @field_validator("phone")
    @classmethod
    def validate_and_normalize(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Phone number is required")
        cleaned = re.sub(r"[\s\-\(\)\.]", "", v)
        if not re.match(r"^\+?[1-9]\d{9,14}$", cleaned):
            raise ValueError("Invalid phone number format")
        normalized = normalize_phone(cleaned)
        if len(normalized) != 13:
            raise ValueError("Phone number must be 10 digits after country code")
        return normalized


class LeadUpdate(BaseModel):
    status: Optional[LeadStatus] = None
    notes: Optional[str] = None


class LeadResponse(BaseModel):
    id: UUID
    phone_number: str
    status: LeadStatus
    source: str
    notes: str
    created_at: datetime
    updated_at: datetime
    last_requested_at: datetime

    model_config = {"from_attributes": True}


class LeadListResponse(BaseModel):
    success: bool = True
    message: str = "Leads retrieved successfully"
    data: list[LeadResponse]
    total: int
    page: int
    page_size: int


class ApiResponse(BaseModel):
    success: bool
    message: str
    data: Optional[dict] = None


class ErrorResponse(BaseModel):
    success: bool = False
    message: str
    errors: list[str] = []