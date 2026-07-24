import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.base import router as base_router
from app.api.calls import router as calls_router
from app.api.leads import router as leads_router
from app.api.routes import router as test_router
from app.api.twiml import router as twiml_router
from app.api.webhooks import router as webhooks_router
from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import setup_logging
from app.database.session import init_db
from app.services.twilio_service import twilio_service
from app.services.voice_agent_service import voice_agent_service

setup_logging()
logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    app = FastAPI(
        title="Sunrise AI - Voice Agent",
        description="Backend API for Sunrise AI Voice Calling Application",
        version="0.4.0",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.frontend_url],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "DELETE"],
        allow_headers=["Content-Type", "Authorization"],
    )

    app.include_router(base_router)
    app.include_router(test_router, prefix="/api")
    app.include_router(leads_router, prefix="/api")
    app.include_router(calls_router, prefix="/api")
    app.include_router(twiml_router)
    app.include_router(webhooks_router)

    register_exception_handlers(app)

    @app.on_event("startup")
    async def startup_event():
        init_db()
        twilio_service.initialize()
        voice_agent_service.initialize()
        logger.info(
            f"Server starting on {settings.host}:{settings.api_port}"
        )
        logger.info(f"Frontend URL: {settings.frontend_url}")
        logger.info(f"Database: {settings.database_url}")
        logger.info(f"Twilio configured: {bool(settings.twilio_account_sid)}")
        logger.info(
            f"Voice provider: {settings.voice_provider} "
            f"(configured: {bool(settings.voice_agent_id)})"
        )
        logger.info(f"Debug mode: {settings.debug}")

    return app


app = create_app()