from pydantic import BaseModel, Field


class TestRequest(BaseModel):
    phone: str = Field(
        ...,
        min_length=10,
        max_length=15,
        pattern=r"^\+?[1-9]\d{9,14}$",
        description="Phone number with optional + prefix, 10-15 digits",
    )


class TestResponse(BaseModel):
    success: bool = True
    phone: str
    message: str = "Connection Successful"


class HealthResponse(BaseModel):
    status: str = "healthy"


class RootResponse(BaseModel):
    message: str = "Voice Agent Backend Running"