from typing import Literal

from pydantic import BaseModel, Field


class TicketCreate(BaseModel):
    title: str = Field(min_length=5, max_length=160)
    message: str = Field(min_length=20, max_length=4000)
    customer_tier: Literal["free", "pro", "business", "enterprise"] = "pro"
    product_area: str = Field(default="general", min_length=2, max_length=80)


class LLMAnalysis(BaseModel):
    summary: str
    priority: Literal["low", "normal", "high", "urgent"]
    sentiment: Literal["positive", "neutral", "negative"]
    tags: list[str]
    suggested_reply: str
    escalation_required: bool


class TicketAnalysisResponse(LLMAnalysis):
    id: int

