from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field


class WebhookPayload(BaseModel):
    ticket_id: Optional[int] = None
    subject: str
    description: str
    customer_email: EmailStr


class Severity:
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class AIResult(BaseModel):
    reply: str
    severity: str = Field(default=Severity.LOW)
    tags: List[str] = Field(default_factory=list)
    create_ticket: bool = Field(default=False)


class WebhookResponse(BaseModel):
    ticket_id: Optional[int] = None
    severity: str
    tags: List[str]
    reply: str
    zammad_status: str
    ticket_created: bool = False


class ChatRequest(BaseModel):
    message: str
    email: EmailStr


class ChatResponse(BaseModel):
    reply: str
    severity: str
    tags: List[str]
    create_ticket: bool = False
    ticket_created: bool = False
    ticket_id: Optional[int] = None
