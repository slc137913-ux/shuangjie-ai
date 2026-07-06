"""Match API endpoints."""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.match import PolicyProductMatch
from app.models.policy import Policy
from app.models.product import Product
from app.schemas.match import (
    MatchResponse, MatchWithDetails, MatchListResponse,
    MatchFeedback, MatchRunResponse,
)

router = APIRouter(prefix="/api/v1/matches", tags=["匹配管理"])


@router.get("", response_model=MatchListResponse)
async def list_matches(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    policy_id: Optional[int] = None,
    product_id: Optional[int] = None,
    min_score: Optional[float] = Query(None, ge=0.0, le=1.0),
    feedback: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(PolicyProductMatch)
        .options(
            selectinload(PolicyProductMatch.policy),
            selectinload(PolicyProductMatch.product).selectinload(Product.company),
        )
    )

    if policy_id:
        query = query.where(PolicyProductMatch.policy_id == policy_id)
    if product_id:
        query = query.where(PolicyProductMatch.product_id == product_id)
    if min_score is not None:
        query = query.where(PolicyProductMatch.relevance_score >= min_score)
    if feedback:
        query = query.where(PolicyProductMatch.user_feedback == feedback)

    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar() or 0

    query = query.order_by(PolicyProductMatch.relevance_score.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    matches = result.scalars().all()

    items = []
    for m in matches:
        m_dict = MatchResponse.model_validate(m).model_dump()
        item = MatchWithDetails(
            **m_dict,
            policy=m.policy,
            product=m.product,
        )
        items.append(item)

    return MatchListResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{match_id}", response_model=MatchWithDetails)
async def get_match(match_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(PolicyProductMatch)
        .options(
            selectinload(PolicyProductMatch.policy),
            selectinload(PolicyProductMatch.product).selectinload(Product.company),
        )
        .where(PolicyProductMatch.id == match_id)
    )
    match = result.scalar_one_or_none()
    if not match:
        raise HTTPException(status_code=404, detail="匹配结果未找到")

    m_dict = MatchResponse.model_validate(match).model_dump()
    return MatchWithDetails(
        **m_dict,
        policy=match.policy,
        product=match.product,
    )


@router.post("/{match_id}/feedback", response_model=MatchResponse)
async def feedback_match(
    match_id: int, data: MatchFeedback, db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(PolicyProductMatch).where(PolicyProductMatch.id == match_id)
    )
    match = result.scalar_one_or_none()
    if not match:
        raise HTTPException(status_code=404, detail="匹配结果未找到")

    if data.feedback not in ("accepted", "rejected"):
        raise HTTPException(status_code=400, detail="反馈值必须为 'accepted' 或 'rejected'")

    match.user_feedback = data.feedback
    await db.flush()
    await db.refresh(match)
    return MatchResponse.model_validate(match)


@router.post("/run-all", response_model=MatchRunResponse)
async def run_all_matching(db: AsyncSession = Depends(get_db)):
    """Trigger matching for all unmatched policies.
    This endpoint will be fully implemented in Phase 6.
    """
    # Count unmatched policies
    subquery = (
        select(PolicyProductMatch.policy_id)
        .distinct()
    )
    result = await db.execute(
        select(func.count(Policy.id)).where(Policy.id.not_in(subquery))
    )
    unmatched_count = result.scalar() or 0

    return MatchRunResponse(
        status="triggered",
        policies_processed=unmatched_count,
        matches_created=0,
    )
