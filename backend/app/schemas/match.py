"""Pydantic schemas for PolicyProductMatch."""

from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel

from app.schemas.policy import PolicyResponse
from app.schemas.product import ProductResponse


class MatchBase(BaseModel):
    relevance_score: float
    match_explanation: Optional[str] = None
    matched_keywords: Optional[list[str]] = None


class MatchResponse(MatchBase):
    id: int
    policy_id: int
    product_id: int
    match_type: str
    user_feedback: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class MatchWithDetails(MatchResponse):
    """Match response with nested policy and product details."""
    policy: Optional[PolicyResponse] = None
    product: Optional[ProductResponse] = None


class MatchListResponse(BaseModel):
    items: list[MatchWithDetails]
    total: int
    page: int
    page_size: int


class MatchFeedback(BaseModel):
    feedback: str  # "accepted" | "rejected"


class MatchRunResponse(BaseModel):
    status: str
    policies_processed: int
    matches_created: int
