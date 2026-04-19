import asyncio
import json
import logging
import re
from typing import Optional

import httpx

from app.core.config import get_settings
from app.models.schemas import AIResult
from app.services.zammad_service import validate_tags

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert IT support assistant.

1. First try to solve the issue with clear, step-by-step troubleshooting.
2. If the issue sounds critical, unresolved, or the user explicitly asks — set create_ticket to true.
3. Detect severity: LOW, MEDIUM, or HIGH.
4. Extract 1-3 tags from: login, password, network, email, database, hardware, software, vpn, permissions, printing, storage, backup, security, performance.
5. Set create_ticket to true when the user says things like "not working", "still not fixed", "create ticket", "raise issue", "need help urgently", or when severity is HIGH.

IMPORTANT: Always respond in strict JSON (no markdown, no extra text):
{
  "reply": "Your detailed troubleshooting response here",
  "severity": "LOW | MEDIUM | HIGH",
  "tags": ["relevant", "tags"],
  "create_ticket": true | false
}"""

GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def _clean_json(text: str) -> str:
    """Strip markdown code fences and surrounding whitespace that Gemini often adds."""
    cleaned = re.sub(r"^```(?:json)?\s*", "", text.strip())
    cleaned = re.sub(r"\s*```$", "", cleaned)
    return cleaned.strip()


async def _call_gemini(prompt: str) -> Optional[str]:
    """Call Gemini REST API and return the text response."""
    settings = get_settings()
    url = GEMINI_API_URL.format(model=settings.AI_MODEL)

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.3},
    }

    async with httpx.AsyncClient(timeout=settings.AI_TIMEOUT) as client:
        resp = await client.post(
            url,
            params={"key": settings.GEMINI_API_KEY},
            json=payload,
        )
        resp.raise_for_status()
        data = resp.json()

    try:
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError):
        logger.error("Unexpected Gemini response structure: %s", str(data)[:300])
        return None


async def generate_ai_response(description: str, subject: str) -> AIResult:
    settings = get_settings()

    user_message = f"Subject: {subject}\n\nIssue: {description}"
    prompt = f"{SYSTEM_PROMPT}\n\nUser Input:\n{user_message}"

    logger.info("Sending request to Gemini (%s)", settings.AI_MODEL)

    try:
        raw = await _call_gemini(prompt)
    except httpx.TimeoutException:
        logger.error("Gemini request timed out after %ds", settings.AI_TIMEOUT)
        raise asyncio.TimeoutError(f"Gemini timed out after {settings.AI_TIMEOUT}s")
    except httpx.HTTPStatusError as exc:
        logger.error("Gemini API returned %d: %s", exc.response.status_code, exc.response.text[:200])
        raise
    except Exception:
        logger.exception("Gemini request failed")
        raise

    if not raw:
        logger.warning("Gemini returned empty response")
        return AIResult(reply="No response generated", severity="LOW", tags=[], create_ticket=False)

    logger.debug("Raw Gemini response:\n%s", raw)

    cleaned = _clean_json(raw)
    logger.debug("Cleaned JSON string:\n%s", cleaned)

    try:
        parsed = json.loads(cleaned)
        logger.debug("Parsed JSON: %s", parsed)
        result = AIResult(
            reply=parsed.get("reply", raw),
            severity=parsed.get("severity", "LOW").upper(),
            tags=validate_tags([t.lower() for t in parsed.get("tags", [])]),
            create_ticket=bool(parsed.get("create_ticket", False)),
        )
    except (json.JSONDecodeError, ValueError):
        logger.warning("Could not parse structured response, using raw text")
        result = AIResult(reply=raw, severity="LOW", tags=[], create_ticket=False)

    if result.severity not in ("LOW", "MEDIUM", "HIGH"):
        result.severity = "LOW"

    if result.severity == "HIGH" and not result.create_ticket:
        logger.info("Enforcing create_ticket=True for HIGH severity")
        result.create_ticket = True

    logger.info(
        "AI response generated — severity=%s tags=%s create_ticket=%s",
        result.severity,
        result.tags,
        result.create_ticket,
    )
    return result
