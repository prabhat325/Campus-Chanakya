"""Pydantic schemas for F6 interaction logging and student recommendations."""

from typing import Literal
from pydantic import BaseModel


ItemType = Literal["club", "event", "course", "internship", "notice"]
InteractionAction = Literal["view", "click", "join", "bookmark"]


class InteractionCreate(BaseModel):
    item_type: ItemType
    item_id: int
    action: InteractionAction = "view"


class RecommendedItem(BaseModel):
    item_id: int
    item_type: ItemType
    title: str
    category: str
    tags: list[str]
    score: float
    reason: str


class RecommendationsResponse(BaseModel):
    strategy: str
    items: list[RecommendedItem]
