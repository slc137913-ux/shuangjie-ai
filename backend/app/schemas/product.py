"""Pydantic schemas for Product."""

from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel


class ProductBase(BaseModel):
    name: str
    name_cn: str
    category: Optional[str] = None
    technical_params: Optional[dict[str, Any]] = None
    certifications: Optional[list[str]] = None
    description: Optional[str] = None
    source_url: Optional[str] = None


class ProductCreate(ProductBase):
    """company_id is taken from the URL path, not the request body."""
    pass


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    name_cn: Optional[str] = None
    category: Optional[str] = None
    technical_params: Optional[dict[str, Any]] = None
    certifications: Optional[list[str]] = None
    description: Optional[str] = None
    source_url: Optional[str] = None


class ProductResponse(ProductBase):
    id: int
    company_id: int
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class ProductListResponse(BaseModel):
    items: list[ProductResponse]
    total: int
