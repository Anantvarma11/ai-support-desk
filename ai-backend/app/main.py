import logging
import sys

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.routes.chat import router as chat_router
from app.routes.webhook import router as webhook_router


def _setup_logging() -> None:
    settings = get_settings()
    logging.basicConfig(
        level=settings.LOG_LEVEL,
        format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        stream=sys.stdout,
    )


_setup_logging()

app = FastAPI(
    title="Xmachina AI Support",
    description="AI-powered customer support backend integrated with Zammad",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(webhook_router)
app.include_router(chat_router)


@app.get("/health")
async def health_check():
    settings = get_settings()
    return {
        "status": "ok",
        "gemini_configured": bool(settings.GEMINI_API_KEY),
        "zammad_configured": bool(settings.ZAMMAD_URL and settings.ZAMMAD_TOKEN),
    }
