"""Pydantic schemas for Policy."""

from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, HttpUrl


class PolicyBase(BaseModel):
    title: str
    issuing_body: str
    publish_date: date
    content: str
    summary: Optional[str] = None
    source_url: str
    category: Optional[str] = None


class PolicyCreate(PolicyBase):
    raw_html_hash: Optional[str] = None


class PolicyUpdate(BaseModel):
    summary: Optional[str] = None
    category: Optional[str] = None


class PolicyResponse(PolicyBase):
    id: int
    raw_html_hash: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class PolicyListResponse(BaseModel):
    items: list[PolicyResponse]
    total: int
    page: int
    page_size: int
