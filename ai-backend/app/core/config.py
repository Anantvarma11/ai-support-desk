import os
from functools import lru_cache
from typing import List

from dotenv import load_dotenv

load_dotenv()


class Settings:
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    ZAMMAD_TOKEN: str = os.getenv("ZAMMAD_TOKEN", "")
    ZAMMAD_URL: str = os.getenv("ZAMMAD_URL", "").rstrip("/")

    AI_MODEL: str = os.getenv("AI_MODEL", "gemini-2.5-flash")
    AI_TIMEOUT: int = 15

    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    @property
    def CORS_ORIGINS(self) -> List[str]:
        raw = os.getenv("CORS_ORIGINS", "*")
        if raw.strip() == "*":
            return ["*"]
        return [o.strip() for o in raw.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
