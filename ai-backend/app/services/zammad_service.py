import logging
from typing import List, Optional

import httpx

from app.core.config import get_settings

logger = logging.getLogger(__name__)

ARTICLE_ENDPOINT = "/api/v1/ticket_articles"
TICKET_ENDPOINT = "/api/v1/tickets"

ALLOWED_TAGS = frozenset([
    "login", "password", "network", "email", "database", "hardware",
    "software", "vpn", "permissions", "printing", "storage", "backup",
    "security", "performance",
])


def validate_tags(tags: List[str]) -> List[str]:
    """Filter tags to only those in the allowed set."""
    filtered = [t for t in tags if t.lower() in ALLOWED_TAGS]
    if len(filtered) != len(tags):
        rejected = [t for t in tags if t.lower() not in ALLOWED_TAGS]
        logger.warning("Rejected invalid tags: %s", rejected)
    return filtered


def _get_headers() -> dict:
    settings = get_settings()
    return {
        "Authorization": f"Token token={settings.ZAMMAD_TOKEN}",
        "Content-Type": "application/json",
    }


async def post_reply(ticket_id: int, body: str, severity: str, tags: List[str]) -> bool:
    """Post an AI-generated reply back to a Zammad ticket. Returns True on success."""
    settings = get_settings()

    if not settings.ZAMMAD_URL or not settings.ZAMMAD_TOKEN:
        logger.error("Zammad URL or token not configured")
        return False

    url = f"{settings.ZAMMAD_URL}{ARTICLE_ENDPOINT}"

    tag_line = f"[Severity: {severity}] [Tags: {', '.join(tags)}]" if tags else f"[Severity: {severity}]"
    full_body = f"{tag_line}\n\n{body}"

    payload = {
        "ticket_id": ticket_id,
        "body": full_body,
        "type": "note",
        "internal": False,
    }

    logger.info("Posting reply to Zammad ticket #%d", ticket_id)

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.post(url, json=payload, headers=_get_headers())
            resp.raise_for_status()
    except httpx.TimeoutException:
        logger.error("Zammad request timed out for ticket #%d", ticket_id)
        return False
    except httpx.HTTPStatusError as exc:
        logger.error(
            "Zammad returned %d for ticket #%d: %s",
            exc.response.status_code,
            ticket_id,
            exc.response.text[:200],
        )
        return False
    except Exception:
        logger.exception("Unexpected error posting to Zammad for ticket #%d", ticket_id)
        return False

    logger.info("Successfully posted reply to Zammad ticket #%d", ticket_id)
    return True


async def _find_or_create_customer(email: str) -> Optional[int]:
    """Look up a Zammad user by email; create one if not found. Returns user ID."""
    settings = get_settings()
    headers = _get_headers()

    search_url = f"{settings.ZAMMAD_URL}/api/v1/users/search?query={email}&limit=1"
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(search_url, headers=headers)
            resp.raise_for_status()
            users = resp.json()
            if users:
                return users[0]["id"]
    except Exception:
        logger.warning("Customer search failed for %s, will try to create", email)

    create_url = f"{settings.ZAMMAD_URL}/api/v1/users"
    user_payload = {
        "email": email,
        "firstname": email.split("@")[0],
        "lastname": "",
        "roles": ["Customer"],
    }
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.post(create_url, json=user_payload, headers=headers)
            resp.raise_for_status()
            return resp.json().get("id")
    except Exception:
        logger.exception("Failed to create customer %s in Zammad", email)
        return None


async def create_ticket(title: str, description: str, email: str) -> Optional[int]:
    """Create a new Zammad ticket. Returns the ticket ID on success, None on failure."""
    settings = get_settings()

    if not settings.ZAMMAD_URL or not settings.ZAMMAD_TOKEN:
        logger.error("Zammad URL or token not configured")
        return None

    customer_id = await _find_or_create_customer(email)
    if not customer_id:
        logger.error("Could not resolve customer for %s — skipping ticket creation", email)
        return None

    url = f"{settings.ZAMMAD_URL}{TICKET_ENDPOINT}"

    payload = {
        "title": title,
        "group": "Users",
        "customer_id": customer_id,
        "article": {
            "subject": title,
            "body": description,
            "type": "note",
            "internal": False,
        },
    }

    logger.info("Creating Zammad ticket — title='%s' customer_id=%d", title, customer_id)

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.post(url, json=payload, headers=_get_headers())
            resp.raise_for_status()
            data = resp.json()
    except httpx.TimeoutException:
        logger.error("Zammad ticket creation timed out for '%s'", title)
        return None
    except httpx.HTTPStatusError as exc:
        logger.error(
            "Zammad returned %d creating ticket '%s': %s",
            exc.response.status_code,
            title,
            exc.response.text[:200],
        )
        return None
    except Exception:
        logger.exception("Unexpected error creating Zammad ticket '%s'", title)
        return None

    ticket_id = data.get("id")
    if not ticket_id:
        logger.error("Zammad response missing 'id' — response: %s", str(data)[:300])
        return None
    logger.info("Zammad ticket created — id=#%d title='%s'", ticket_id, title)
    return ticket_id


def map_severity_to_priority(severity: str) -> int:
    """Map AI severity label to Zammad priority_id."""
    return {"LOW": 1, "MEDIUM": 2, "HIGH": 3}.get(severity, 2)


async def update_ticket(ticket_id: int, priority_id: int, tags: List[str]) -> bool:
    """Update a Zammad ticket's priority and tags. Returns True on success."""
    settings = get_settings()

    if not settings.ZAMMAD_URL or not settings.ZAMMAD_TOKEN:
        logger.error("Zammad URL or token not configured")
        return False

    url = f"{settings.ZAMMAD_URL}{TICKET_ENDPOINT}/{ticket_id}"

    payload = {
        "priority_id": priority_id,
        "tags": tags,
    }

    logger.info(
        "Updating Zammad ticket #%d — priority_id=%d tags=%s",
        ticket_id,
        priority_id,
        tags,
    )

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.put(url, json=payload, headers=_get_headers())
            resp.raise_for_status()
    except httpx.TimeoutException:
        logger.error("Zammad update timed out for ticket #%d", ticket_id)
        return False
    except httpx.HTTPStatusError as exc:
        logger.error(
            "Zammad returned %d updating ticket #%d: %s",
            exc.response.status_code,
            ticket_id,
            exc.response.text[:200],
        )
        return False
    except Exception:
        logger.exception("Unexpected error updating Zammad ticket #%d", ticket_id)
        return False

    logger.info("Successfully updated Zammad ticket #%d", ticket_id)
    return True
