import asyncio
import logging

from fastapi import APIRouter, HTTPException

from app.models.schemas import ChatRequest, ChatResponse
from app.services.ai_service import generate_ai_response
from app.services.zammad_service import create_ticket, map_severity_to_priority, post_reply, update_ticket

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest):
    logger.info("💬 CHAT REQUEST — email=%s message='%s'", payload.email, payload.message[:120])

    try:
        ai_result = await generate_ai_response(
            description=payload.message,
            subject="Chat message",
        )
    except asyncio.TimeoutError:
        raise HTTPException(status_code=504, detail="AI response timed out")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"AI service error: {exc}")

    logger.info(
        "🤖 AI REPLY — severity=%s tags=%s create_ticket=%s",
        ai_result.severity,
        ai_result.tags,
        ai_result.create_ticket,
    )

    ticket_created = False
    ticket_id = None

    if ai_result.create_ticket:
        logger.info("🎫 Intent detected — creating Zammad ticket for %s", payload.email)

        ticket_id = await create_ticket(
            title=f"Support: {payload.message[:80]}",
            description=payload.message,
            email=payload.email,
        )
        ticket_created = ticket_id is not None

        if ticket_created:
            logger.info("🎫 Ticket #%d created for %s", ticket_id, payload.email)

            reply_ok = await post_reply(
                ticket_id=ticket_id,
                body=ai_result.reply,
                severity=ai_result.severity,
                tags=ai_result.tags,
            )
            if reply_ok:
                logger.info("💬 AI reply posted to ticket #%d", ticket_id)
            else:
                logger.warning("💬 Failed to post AI reply to ticket #%d", ticket_id)

            priority_id = map_severity_to_priority(ai_result.severity)
            update_ok = await update_ticket(
                ticket_id=ticket_id,
                priority_id=priority_id,
                tags=ai_result.tags,
            )
            if update_ok:
                logger.info(
                    "🏷️ Ticket #%d updated — priority_id=%d tags=%s",
                    ticket_id,
                    priority_id,
                    ai_result.tags,
                )
            else:
                logger.warning("🏷️ Failed to update ticket #%d", ticket_id)
        else:
            logger.warning("🎫 Ticket creation failed for %s", payload.email)
            ticket_id = None

    return ChatResponse(
        reply=ai_result.reply,
        severity=ai_result.severity,
        tags=ai_result.tags,
        create_ticket=ai_result.create_ticket,
        ticket_created=ticket_created,
        ticket_id=ticket_id,
    )
