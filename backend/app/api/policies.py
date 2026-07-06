"""Policy API endpoints."""

from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.policy import Policy
from app.models.match import PolicyProductMatch
from app.schemas.policy import (
    PolicyCreate, PolicyUpdate, PolicyResponse, PolicyListResponse,
)

router = APIRouter(prefix="/api/v1/policies", tags=["政策管理"])


@router.get("", response_model=PolicyListResponse)
async def list_policies(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    issuing_body: Optional[str] = None,
    category: Optional[str] = None,
    keyword: Optional[str] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    db: AsyncSession = Depends(get_db),
):
    query = select(Policy)

    if issuing_body:
        query = query.where(Policy.issuing_body == issuing_body)
    if category:
        query = query.where(Policy.category == category)
    if keyword:
        query = query.where(
            or_(
                Policy.title.contains(keyword),
                Policy.content.contains(keyword),
            )
        )
    if date_from:
        query = query.where(Policy.publish_date >= date_from)
    if date_to:
        query = query.where(Policy.publish_date <= date_to)

    # Total count
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar() or 0

    # Paginated results
    query = query.order_by(Policy.publish_date.desc(), Policy.id.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    policies = result.scalars().all()

    return PolicyListResponse(
        items=[PolicyResponse.model_validate(p) for p in policies],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{policy_id}", response_model=PolicyResponse)
async def get_policy(policy_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Policy).where(Policy.id == policy_id))
    policy = result.scalar_one_or_none()
    if not policy:
        raise HTTPException(status_code=404, detail="政策未找到")
    return PolicyResponse.model_validate(policy)


@router.post("", response_model=PolicyResponse, status_code=201)
async def create_policy(data: PolicyCreate, db: AsyncSession = Depends(get_db)):
    policy = Policy(**data.model_dump())
    db.add(policy)
    await db.flush()
    await db.refresh(policy)
    return PolicyResponse.model_validate(policy)


@router.put("/{policy_id}", response_model=PolicyResponse)
async def update_policy(
    policy_id: int, data: PolicyUpdate, db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Policy).where(Policy.id == policy_id))
    policy = result.scalar_one_or_none()
    if not policy:
        raise HTTPException(status_code=404, detail="政策未找到")

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(policy, key, value)

    await db.flush()
    await db.refresh(policy)
    return PolicyResponse.model_validate(policy)


@router.delete("/{policy_id}", status_code=204)
async def delete_policy(policy_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Policy).where(Policy.id == policy_id))
    policy = result.scalar_one_or_none()
    if not policy:
        raise HTTPException(status_code=404, detail="政策未找到")
    await db.delete(policy)
    await db.flush()
