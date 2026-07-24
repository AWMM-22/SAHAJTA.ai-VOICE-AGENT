import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Enum, Integer, String, Text, Uuid

from app.database.session import Base


class LeadStatus(str, enum.Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class CallStatus(str, enum.Enum):
    NOT_STARTED = "NOT_STARTED"
    INITIATED = "INITIATED"
    RINGING = "RINGING"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    BUSY = "BUSY"
    NO_ANSWER = "NO_ANSWER"
    CANCELED = "CANCELED"


class ConversationStatus(str, enum.Enum):
    NOT_STARTED = "NOT_STARTED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class Lead(Base):
    __tablename__ = "leads"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    phone_number = Column(String(15), nullable=False, index=True)
    status = Column(Enum(LeadStatus), default=LeadStatus.PENDING, nullable=False)
    source = Column(String(100), default="website")
    notes = Column(Text, default="")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    last_requested_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    call_sid = Column(String(100), default="")
    call_status = Column(Enum(CallStatus), default=CallStatus.NOT_STARTED, nullable=False)
    call_started_at = Column(DateTime, nullable=True)
    call_ended_at = Column(DateTime, nullable=True)
    call_duration = Column(Integer, nullable=True)
    error_message = Column(Text, default="")
    conversation_status = Column(Enum(ConversationStatus), default=ConversationStatus.NOT_STARTED, nullable=False)
    conversation_started_at = Column(DateTime, nullable=True)
    conversation_ended_at = Column(DateTime, nullable=True)
    language_detected = Column(String(20), default="")
    voice_provider = Column(String(50), default="")
    conversation_id = Column(String(100), default="")