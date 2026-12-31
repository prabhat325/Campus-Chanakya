"""Pydantic schemas for admin moderation review queue (F5)."""

from typing import Literal
from pydantic import BaseModel


AdminDecision = Literal["approved", "rejected"]


class ModerationReviewItem(BaseModel):
    id: int
    post_id: int
    post_title: str
    post_content: str
    post_category: str
    labels: list[str]
    confidence: float
    model_name: str
    model_version: str
    admin_decision: str
    created_at: str


class ModerationDecisionRequest(BaseModel):
    decision: AdminDecision
