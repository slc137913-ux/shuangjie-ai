"""Competitive gap analysis service."""

from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.company import Company
from app.models.product import Product
from app.models.match import PolicyProductMatch
from app.models.policy import Policy


class GapAnalyzer:
    """Analyze competitive gaps between companies on policy alignment."""

    async def get_company_gaps(
        self, company_id: int, db: AsyncSession
    ) -> list[dict]:
        """Find policies where the company scores low (gaps)."""
        # Get company's product IDs
        prod_result = await db.execute(
            select(Product.id).where(Product.company_id == company_id)
        )
        product_ids = [r[0] for r in prod_result]

        if not product_ids:
            return []

        # Find policies with below-threshold matches
        query = (
            select(
                Policy.id,
                Policy.title,
                Policy.issuing_body,
                Policy.publish_date,
                func.avg(PolicyProductMatch.relevance_score),
            )
            .select_from(PolicyProductMatch)
            .join(Policy)
            .where(
                and_(
                    PolicyProductMatch.product_id.in_(product_ids),
                    PolicyProductMatch.relevance_score < 0.5,
                )
            )
            .group_by(Policy.id)
            .order_by(func.avg(PolicyProductMatch.relevance_score).asc())
        )
        result = await db.execute(query)
        rows = result.all()

        return [
            {
                "policy_id": row.id,
                "policy_title": row.title,
                "issuing_body": row.issuing_body,
                "publish_date": str(row.publish_date),
                "avg_relevance": round(float(row[4]), 4),
            }
            for row in rows
        ]

    async def get_competitive_landscape(
        self, db: AsyncSession
    ) -> list[dict]:
        """Aggregate view: which company aligns best with policies."""
        query = (
            select(
                Company.id,
                Company.name_cn,
                func.sum(PolicyProductMatch.relevance_score),
                func.count(func.distinct(PolicyProductMatch.policy_id)),
                func.avg(PolicyProductMatch.relevance_score),
            )
            .select_from(PolicyProductMatch)
            .join(Product, PolicyProductMatch.product_id == Product.id)
            .join(Company, Product.company_id == Company.id)
            .group_by(Company.id, Company.name_cn)
            .order_by(func.sum(PolicyProductMatch.relevance_score).desc())
        )
        result = await db.execute(query)
        rows = result.all()

        return [
            {
                "company_id": row.id,
                "company_name": row.name_cn,
                "total_match_score": round(float(row[2]), 4),
                "policy_coverage": row[3],
                "avg_score": round(float(row[4]), 4),
            }
            for row in rows
        ]
