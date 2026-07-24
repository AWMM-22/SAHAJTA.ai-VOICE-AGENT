import logging

from fastapi import APIRouter

from app.schemas.test import TestRequest, TestResponse

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/test", response_model=TestResponse)
async def test_connection(payload: TestRequest):
    logger.info(f"Test connection request received for phone: {payload.phone}")
    return TestResponse(phone=payload.phone)