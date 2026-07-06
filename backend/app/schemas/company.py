"""Pydantic schemas for Company."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class CompanyBase(BaseModel):
    name: str
    name_cn: str
    description: Optional[str] = None
    website: Optional[str] = None
    is_competitor: bool = True


class CompanyCreate(CompanyBase):
    pass


class CompanyUpdate(BaseModel):
    name: Optional[str] = None
    name_cn: Optional[str] = None
    description: Optional[str] = None
    website: Optional[str] = None
    is_competitor: Optional[bool] = None


class CompanyResponse(CompanyBase):
    id: int
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class CompanyListResponse(BaseModel):
    items: list[CompanyResponse]
    total: int
