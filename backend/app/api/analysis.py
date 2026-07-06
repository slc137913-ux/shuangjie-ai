"""Analysis API endpoints."""

from datetime import date, timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func, and_
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.policy import Policy
from app.models.company import Company
from app.models.product import Product
from app.models.match import PolicyProductMatch
from app.schemas.analysis import (
    DashboardStats, PolicyImpactResponse, PolicyImpactItem,
    CompanyGapResponse, CompanyGapItem,
    LandscapeResponse, LandscapeItem,
)

router = APIRouter(prefix="/api/v1/analysis", tags=["分析报告"])


@router.get("/dashboard-stats", response_model=DashboardStats)
async def get_dashboard_stats(db: AsyncSession = Depends(get_db)):
    # Total counts
    policy_count = (await db.execute(select(func.count(Policy.id)))).scalar() or 0
    company_count = (await db.execute(select(func.count(Company.id)))).scalar() or 0
    product_count = (await db.execute(select(func.count(Product.id)))).scalar() or 0
    match_count = (await db.execute(select(func.count(PolicyProductMatch.id)))).scalar() or 0

    # Recent policies (last 30 days)
    thirty_days_ago = date.today() - timedelta(days=30)
    recent = (
        await db.execute(
            select(func.count(Policy.id)).where(Policy.publish_date >= thirty_days_ago)
        )
    ).scalar() or 0

    return DashboardStats(
        total_policies=policy_count,
        total_companies=company_count,
        total_products=product_count,
        total_matches=match_count,
        recent_policies=recent,
    )


@router.get("/policy-impact/{policy_id}", response_model=PolicyImpactResponse)
async def get_policy_impact(policy_id: int, db: AsyncSession = Depends(get_db)):
    # Verify policy exists
    result = await db.execute(select(Policy).where(Policy.id == policy_id))
    policy = result.scalar_one_or_none()
    if not policy:
        raise HTTPException(status_code=404, detail="政策未找到")

    # Get matches grouped by company
    query = (
        select(
            Company.id,
            Company.name_cn,
            func.avg(PolicyProductMatch.relevance_score),
            func.max(PolicyProductMatch.relevance_score),
            func.count(PolicyProductMatch.id),
        )
        .select_from(PolicyProductMatch)
        .join(Product, PolicyProductMatch.product_id == Product.id)
        .join(Company, Product.company_id == Company.id)
        .where(PolicyProductMatch.policy_id == policy_id)
        .group_by(Company.id, Company.name_cn)
        .order_by(func.avg(PolicyProductMatch.relevance_score).desc())
    )
    results = await db.execute(query)
    rows = results.all()

    impacts = [
        PolicyImpactItem(
            company_name=row.name_cn,
            company_id=row.id,
            avg_relevance=round(float(row[2]), 4),
            max_relevance=round(float(row[3]), 4),
            match_count=row[4],
            top_keywords=[],
        )
        for row in rows
    ]

    return PolicyImpactResponse(
        policy_id=policy_id,
        policy_title=policy.title,
        impacts=impacts,
    )


@router.get("/company-gap/{company_id}", response_model=CompanyGapResponse)
async def get_company_gap(company_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Company).where(Company.id == company_id))
    company = result.scalar_one_or_none()
    if not company:
        raise HTTPException(status_code=404, detail="公司未找到")

    # Get company's product IDs
    prod_result = await db.execute(
        select(Product.id).where(Product.company_id == company_id)
    )
    product_ids = [r[0] for r in prod_result.all()]

    if not product_ids:
        return CompanyGapResponse(
            company_id=company_id,
            company_name=company.name_cn,
            total_relevant_policies=0,
            gaps=[],
        )

    # Find policies with low relevance scores (gaps)
    query = (
        select(
            Policy.id,
            Policy.title,
            Policy.issuing_body,
            Policy.publish_date,
            func.avg(PolicyProductMatch.relevance_score),
        )
        .select_from(PolicyProductMatch)
        .join(Policy, PolicyProductMatch.policy_id == Policy.id)
        .where(
            and_(
                PolicyProductMatch.product_id.in_(product_ids),
                PolicyProductMatch.relevance_score < 0.5,
            )
        )
        .group_by(Policy.id, Policy.title, Policy.issuing_body, Policy.publish_date)
        .order_by(func.avg(PolicyProductMatch.relevance_score).asc())
    )
    results = await db.execute(query)
    rows = results.all()

    gaps = [
        CompanyGapItem(
            policy_id=row.id,
            policy_title=row.title,
            issuing_body=row.issuing_body,
            publish_date=str(row.publish_date),
            avg_relevance=round(float(row[4]), 4),
        )
        for row in rows
    ]

    return CompanyGapResponse(
        company_id=company_id,
        company_name=company.name_cn,
        total_relevant_policies=len(gaps),
        gaps=gaps,
    )


@router.get("/competitive-landscape", response_model=LandscapeResponse)
async def get_landscape(db: AsyncSession = Depends(get_db)):
    query = (
        select(
            Company.id,
            Company.name_cn,
            func.sum(PolicyProductMatch.relevance_score),
            func.count(func.distinct(PolicyProductMatch.policy_id)),
        )
        .select_from(PolicyProductMatch)
        .join(Product, PolicyProductMatch.product_id == Product.id)
        .join(Company, Product.company_id == Company.id)
        .group_by(Company.id, Company.name_cn)
        .order_by(func.sum(PolicyProductMatch.relevance_score).desc())
    )
    results = await db.execute(query)
    rows = results.all()

    items = [
        LandscapeItem(
            company_id=row.id,
            company_name=row.name_cn,
            total_match_score=round(float(row[2]), 4),
            policy_coverage=row[3],
        )
        for row in rows
    ]

    return LandscapeResponse(
        items=items,
        total_policies_analyzed=len(set(item.policy_coverage for item in items)),
    )
