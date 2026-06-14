import json
import re

import httpx

from app.core.config import settings
from app.schemas.ticket import LLMAnalysis, TicketCreate


SYSTEM_PROMPT = """
You are an AI support operations assistant.
Analyze a support ticket and return strict JSON with these keys:
summary, priority, sentiment, tags, suggested_reply, escalation_required.
priority must be one of low, normal, high, urgent.
sentiment must be one of positive, neutral, negative.
tags must be an array of short lowercase strings.
"""


async def analyze_ticket(ticket: TicketCreate) -> LLMAnalysis:
    if not settings.openai_api_key:
        return _fallback_analysis(ticket)

    try:
        payload = {
            "model": settings.openai_model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": ticket.model_dump_json()},
            ],
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
        }
        headers = {"Authorization": f"Bearer {settings.openai_api_key}"}
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post(
                f"{settings.openai_base_url.rstrip('/')}/chat/completions",
                headers=headers,
                json=payload,
            )
            response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
        return LLMAnalysis.model_validate_json(content)
    except Exception:
        return _fallback_analysis(ticket)


def _fallback_analysis(ticket: TicketCreate) -> LLMAnalysis:
    text = f"{ticket.title} {ticket.message}".lower()
    urgent_markers = ["down", "unavailable", "failed", "double charge", "security", "breach", "urgent"]
    high_markers = ["error", "bug", "payment", "login", "dashboard", "production"]
    negative_markers = ["angry", "unhappy", "bad", "failed", "broken", "charged twice", "not working"]

    priority = "normal"
    if any(marker in text for marker in urgent_markers) or ticket.customer_tier in {"business", "enterprise"}:
        priority = "urgent"
    elif any(marker in text for marker in high_markers):
        priority = "high"
    elif len(ticket.message) < 80:
        priority = "low"

    sentiment = "negative" if any(marker in text for marker in negative_markers) else "neutral"

    tags = {ticket.product_area.lower(), ticket.customer_tier.lower()}
    keyword_tags = {
        "billing": ["payment", "charge", "subscription", "invoice"],
        "auth": ["login", "password", "jwt", "account"],
        "reliability": ["down", "unavailable", "timeout", "production"],
        "integration": ["api", "webhook", "websocket", "integration"],
    }
    for tag, keywords in keyword_tags.items():
        if any(keyword in text for keyword in keywords):
            tags.add(tag)

    summary = _summarize(ticket.message)
    escalation_required = priority in {"high", "urgent"} or ticket.customer_tier in {"business", "enterprise"}

    return LLMAnalysis(
        summary=summary,
        priority=priority,
        sentiment=sentiment,
        tags=sorted(tags),
        suggested_reply=_build_reply(ticket, summary, escalation_required),
        escalation_required=escalation_required,
    )


def _summarize(message: str) -> str:
    compact = re.sub(r"\s+", " ", message).strip()
    if len(compact) <= 140:
        return compact
    return f"{compact[:137].rstrip()}..."


def _build_reply(ticket: TicketCreate, summary: str, escalation_required: bool) -> str:
    next_step = (
        "I am escalating this to the engineering team and will keep you updated with the next status change."
        if escalation_required
        else "I will review the details and follow up with a practical next step."
    )
    return (
        f"Hi, thanks for contacting support. I understand the issue as: {summary} "
        f"The ticket is related to {ticket.product_area}. {next_step}"
    )

