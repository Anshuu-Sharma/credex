import re
from typing import List, Optional

from fastapi import APIRouter
from pydantic import BaseModel
from app.services.gemini_service import chat_with_gemini

router = APIRouter(prefix="/api/chat", tags=["chat"])

# Keyword → path for convention-based navigation (last user message only)
NAV_KEYWORDS = [
    (r"\b(onboarding|portfolio|new application|loan portfolio|entity)\b", "/onboarding"),
    (r"\b(ingestion|upload|documents|dashboard|data sources)\b", "/ingestion"),
    (r"\b(extraction|extract|risk explorer|schema)\b", "/extraction"),
    (r"\b(analysis|report|decision|score|swot|cam|credit report)\b", "/analysis"),
]

# Friendly confirmation when we navigate (so we don't show Gemini asking for clarification)
NAV_CONFIRMATIONS = {
    "/onboarding": "Sure, taking you to Onboarding.",
    "/ingestion": "Sure, taking you to Document ingestion.",
    "/extraction": "Sure, taking you to Extraction.",
    "/analysis": "Sure, taking you to Analysis.",
}


def get_navigation_path(last_user_message: str) -> Optional[str]:
    """If the last user message asks to go somewhere, return the path; else None."""
    if not last_user_message or not last_user_message.strip():
        return None
    lower = last_user_message.strip().lower()
    # Only trigger on clear navigation intent (go to, take me, open, show me, navigate)
    if not re.search(
        r"\b(go to|take me to|open|show (me )?|navigate to|switch to|visit)\b",
        lower,
    ):
        return None
    for pattern, path in NAV_KEYWORDS:
        if re.search(pattern, lower, re.IGNORECASE):
            return path
    return None


class ChatMessage(BaseModel):
    role: str  # "user" | "bot"
    text: str


class ChatRequest(BaseModel):
    messages: List[ChatMessage]


class ChatResponse(BaseModel):
    text: str
    navigate_to: Optional[str] = None


@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Chat with Credex assistant. Uses backend Gemini key. Returns navigate_to when user asks to go to a section."""
    payload = [{"role": m.role, "text": m.text} for m in request.messages]
    text = await chat_with_gemini(payload)

    navigate_to = None
    for m in reversed(request.messages):
        if m.role == "user" and m.text.strip():
            navigate_to = get_navigation_path(m.text)
            break

    # When navigating, reply with a short confirmation instead of Gemini's clarification
    if navigate_to and navigate_to in NAV_CONFIRMATIONS:
        text = NAV_CONFIRMATIONS[navigate_to]

    return ChatResponse(text=text, navigate_to=navigate_to)
