"""Pydantic schemas for analysis endpoints."""

from typing import Optional
from pydantic import BaseModel


class DashboardStats(BaseModel):
    total_policies: int
    total_companies: int
    total_products: int
    total_matches: int
    recent_policies: int  # last 30 days


class PolicyImpactItem(BaseModel):
    company_name: str
    company_id: int
    avg_relevance: float
    max_relevance: float
    match_count: int
    top_keywords: list[str]


class PolicyImpactResponse(BaseModel):
    policy_id: int
    policy_title: str
    impacts: list[PolicyImpactItem]


class CompanyGapItem(BaseModel):
    policy_id: int
    policy_title: str
    issuing_body: str
    publish_date: str
    avg_relevance: float
    gap_description: Optional[str] = None


class CompanyGapResponse(BaseModel):
    company_id: int
    company_name: str
    total_relevant_policies: int
    gaps: list[CompanyGapItem]


class LandscapeItem(BaseModel):
    company_id: int
    company_name: str
    total_match_score: float
    policy_coverage: int  # number of policies matched
    top_category: Optional[str] = None


class LandscapeResponse(BaseModel):
    items: list[LandscapeItem]
    total_policies_analyzed: int
