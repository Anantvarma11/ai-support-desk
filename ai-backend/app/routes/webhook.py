import asyncio
import logging

from fastapi import APIRouter, HTTPException

from app.models.schemas import WebhookPayload, WebhookResponse
from app.services.ai_service import generate_ai_response
from app.services.zammad_service import (
    create_ticket,
    map_severity_to_priority,
    post_reply,
    update_ticket,
)

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/webhook", response_model=WebhookResponse)
async def receive_webhook(payload: WebhookPayload):
    logger.info(
        "WEBHOOK RECEIVED — ticket=#%s subject='%s' customer=%s",
        payload.ticket_id or "new",
        payload.subject,
        payload.customer_email,
    )
    logger.info("Description: %s", payload.description[:200])

    try:
        ai_result = await generate_ai_response(
            description=payload.description,
            subject=payload.subject,
        )
    except asyncio.TimeoutError:
        raise HTTPException(status_code=504, detail="AI response timed out")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"AI service error: {exc}")

    logger.info(
        "AI REPLY — severity=%s tags=%s reply=%s",
        ai_result.severity,
        ai_result.tags,
        ai_result.reply[:120],
    )

    ticket_id = payload.ticket_id
    ticket_created = False
    zammad_ok = False

    if ticket_id:
        zammad_ok = await post_reply(
            ticket_id=ticket_id,
            body=ai_result.reply,
            severity=ai_result.severity,
            tags=ai_result.tags,
        )

    if not zammad_ok:
        if ticket_id:
            logger.info("Ticket #%d not found in Zammad, creating new ticket", ticket_id)
        new_id = await create_ticket(
            title=payload.subject,
            description=payload.description,
            email=payload.customer_email,
        )
        if new_id:
            ticket_id = new_id
            ticket_created = True
            logger.info("Created Zammad ticket #%d", ticket_id)

            zammad_ok = await post_reply(
                ticket_id=ticket_id,
                body=ai_result.reply,
                severity=ai_result.severity,
                tags=ai_result.tags,
            )

            priority_id = map_severity_to_priority(ai_result.severity)
            await update_ticket(
                ticket_id=ticket_id,
                priority_id=priority_id,
                tags=ai_result.tags,
            )
        else:
            logger.error("Failed to create ticket for %s", payload.customer_email)

    zammad_status = "sent" if zammad_ok else "failed"
    if not zammad_ok:
        logger.warning("Zammad reply failed for ticket #%s", ticket_id)

    return WebhookResponse(
        ticket_id=ticket_id,
        severity=ai_result.severity,
        tags=ai_result.tags,
        reply=ai_result.reply,
        zammad_status=zammad_status,
        ticket_created=ticket_created,
    )
