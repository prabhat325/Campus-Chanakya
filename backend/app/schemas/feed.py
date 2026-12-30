"""Pydantic schemas for Clean Feed anonymous discussions and voting."""

from typing import Literal
from pydantic import BaseModel, Field


VoteDirection = Literal[1, -1]


class FeedPostCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=160)
    content: str = Field(..., min_length=5, max_length=2000)
    category: str = Field(default="General")


class FeedVoteRequest(BaseModel):
    vote: VoteDirection


class FeedPostResponse(BaseModel):
    id: int
    title: str
    content: str
    category: str
    author_alias: str
    moderation_status: str
    upvotes: int
    downvotes: int
    created_at: str
