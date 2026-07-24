import logging

from fastapi import APIRouter

from app.schemas.test import HealthResponse, RootResponse

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/", response_model=RootResponse)
async def root():
    logger.info("Root endpoint called")
    return RootResponse()


@router.get("/health", response_model=HealthResponse)
async def health():
    logger.info("Health check endpoint called")
    return HealthResponse()