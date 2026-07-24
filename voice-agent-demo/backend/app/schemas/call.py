from uuid import UUID

from pydantic import BaseModel


class CallRequest(BaseModel):
    lead_id: UUID


class CallResponse(BaseModel):
    success: bool = True
    call_sid: str
    status: str = "CALL_INITIATED"