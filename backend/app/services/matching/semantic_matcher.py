"""Semantic matching engine: two-stage vector + LLM matching pipeline.

Stage 1: Vector search (sentence-transformers + ChromaDB) for candidate recall
Stage 2: LLM deep analysis on top candidates for precision
"""

import json
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.policy import Policy
from app.models.product import Product
from app.models.company import Company
from app.models.match import PolicyProductMatch
from app.services.embedding.embedder import get_embedder
from app.services.embedding.vector_store import get_vector_store
from app.services.llm.client import get_llm_client
from app.services.matching.prompts import (
    MATCH_ANALYSIS_SYSTEM_PROMPT,
    MATCH_ANALYSIS_USER_PROMPT,
    POLICY_SUMMARY_SYSTEM_PROMPT,
    POLICY_SUMMARY_USER_PROMPT,
)


class SemanticMatcher:
    """Two-stage semantic matcher: vector recall + LLM analysis."""

    def __init__(self):
        self.embedder = get_embedder()
        self.vector_store = get_vector_store()
        self.llm = get_llm_client()

    async def process_policy(self, policy_id: int, db: AsyncSession) -> int:
        """Full matching pipeline for a single policy.

        Args:
            policy_id: The policy to match against all products.
            db: Database session.

        Returns:
            Number of matches created.
        """
        # 1. Load policy
        result = await db.execute(select(Policy).where(Policy.id == policy_id))
        policy = result.scalar_one_or_none()
        if not policy:
            return 0

        # Ensure LLM summary exists
        if not policy.summary:
            await self._generate_summary(policy, db)

        # 2. Generate policy embedding and search
        policy_text = f"{policy.title}\n{policy.summary or policy.content[:2000]}"
        # Chunk long texts
        chunks = self._chunk_text(policy_text)
        chunk_embeddings = self.embedder.encode(chunks)

        # Store embeddings
        self.vector_store.add_policy_embeddings(policy_id, chunks, chunk_embeddings)

        # 3. Vector search: find candidate products
        candidate_scores = {}  # product_id -> max_score
        for chunk_emb in chunk_embeddings:
            results = self.vector_store.search_products(
                chunk_emb, top_k=settings.vector_search_top_k
            )
            if not results["ids"] or not results["distances"]:
                continue

            for ids_batch, dists_batch in zip(results["ids"], results["distances"]):
                for doc_id, dist in zip(ids_batch, dists_batch):
                    # Extract product_id from "product_123" id format
                    if doc_id.startswith("product_"):
                        pid = int(doc_id.split("_")[1])
                        score = 1.0 - dist  # Convert distance to similarity
                        if pid not in candidate_scores or score > candidate_scores[pid]:
                            candidate_scores[pid] = score

        # 4. Filter by threshold
        candidates = [
            (pid, score)
            for pid, score in candidate_scores.items()
            if score >= settings.relevance_threshold
        ]
        candidates.sort(key=lambda x: x[1], reverse=True)

        if not candidates:
            return 0

        # 5. LLM deep analysis on top candidates
        top_candidates = candidates[: settings.llm_analysis_top_k]
        matches_created = 0

        for product_id, vector_score in top_candidates:
            # Load product with company
            prod_result = await db.execute(
                select(Product).where(Product.id == product_id)
            )
            product = prod_result.scalar_one_or_none()
            if not product:
                continue

            comp_result = await db.execute(
                select(Company).where(Company.id == product.company_id)
            )
            company = comp_result.scalar_one_or_none()

            # LLM analysis
            llm_result = await self._analyze_match(policy, product, company)

            # Combine scores: weighted average of vector + LLM scores
            llm_score = llm_result.get("relevance_score", vector_score)
            combined_score = 0.3 * vector_score + 0.7 * llm_score

            # Save match
            match = PolicyProductMatch(
                policy_id=policy_id,
                product_id=product_id,
                relevance_score=round(combined_score, 4),
                match_explanation=llm_result.get("match_explanation", ""),
                matched_keywords=llm_result.get("matched_keywords", []),
                match_type="auto",
            )
            db.add(match)
            matches_created += 1

        await db.flush()
        return matches_created

    async def _generate_summary(self, policy: Policy, db: AsyncSession):
        """Generate policy summary using LLM."""
        from app.services.llm.client import get_llm_client
        llm = get_llm_client()

        prompt = POLICY_SUMMARY_USER_PROMPT.format(
            title=policy.title,
            issuing_body=policy.issuing_body,
            publish_date=policy.publish_date,
            content=policy.content[:4000],
        )
        result = await llm.chat_json(
            POLICY_SUMMARY_SYSTEM_PROMPT, prompt
        )
        if result:
            policy.summary = result.get("summary", "")[:500]
            policy.category = result.get("category", "")
            if result.get("relevant_to_power_equipment") is False:
                policy.category = "其他"

    async def _analyze_match(
        self,
        policy: Policy,
        product: Product,
        company: Optional[Company],
    ) -> dict:
        """Use LLM to deeply analyze the match between a policy and product."""
        company_name = company.name_cn if company else "未知"
        params_str = json.dumps(product.technical_params or {}, ensure_ascii=False)
        certs_str = json.dumps(product.certifications or [], ensure_ascii=False)

        prompt = MATCH_ANALYSIS_USER_PROMPT.format(
            policy_title=policy.title,
            issuing_body=policy.issuing_body,
            publish_date=policy.publish_date,
            policy_summary=policy.summary or policy.content[:500],
            policy_excerpts=policy.content[:1500],
            product_name=product.name_cn,
            company_name=company_name,
            product_category=product.category or "未分类",
            technical_params=params_str,
            certifications=certs_str,
        )
        return await self.llm.chat_json(MATCH_ANALYSIS_SYSTEM_PROMPT, prompt)

    def _chunk_text(self, text: str, chunk_size: int = 512) -> list[str]:
        """Split text into overlapping chunks."""
        if len(text) <= chunk_size:
            return [text]
        chunks = []
        overlap = 64
        start = 0
        while start < len(text):
            end = start + chunk_size
            chunks.append(text[start:end])
            start = end - overlap
        return chunks


async def run_matching_for_policy(
    policy_id: int, db: AsyncSession
) -> int:
    """Convenience function to run matching for a single policy."""
    matcher = SemanticMatcher()
    return await matcher.process_policy(policy_id, db)


async def run_matching_for_all_unmatched(
    db: AsyncSession,
) -> dict:
    """Run matching for all policies that don't have matches yet."""
    from sqlalchemy import select, func

    # Find policies without matches
    subq = select(PolicyProductMatch.policy_id).distinct()
    result = await db.execute(
        select(Policy).where(Policy.id.not_in(subq))
    )
    unmatched_policies = result.scalars().all()

    matcher = SemanticMatcher()
    total_matches = 0
    for policy in unmatched_policies:
        count = await matcher.process_policy(policy.id, db)
        total_matches += count

    return {
        "policies_processed": len(unmatched_policies),
        "matches_created": total_matches,
    }
