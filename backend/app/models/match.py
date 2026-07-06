"""Policy-Product Match ORM model — stores semantic matching results."""

from sqlalchemy import (
    Column, Integer, Float, String, Text, ForeignKey,
    DateTime, UniqueConstraint, func,
)
from sqlalchemy.types import JSON
from sqlalchemy.orm import relationship
from app.database import Base


class PolicyProductMatch(Base):
    __tablename__ = "policy_product_matches"

    id = Column(Integer, primary_key=True)
    policy_id = Column(Integer, ForeignKey("policies.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    relevance_score = Column(Float, nullable=False)
    match_explanation = Column(Text, nullable=True)
    matched_keywords = Column(JSON, nullable=True)
    match_type = Column(String(50), default="auto")
    user_feedback = Column(String(20), nullable=True)  # "accepted" | "rejected"
    created_at = Column(DateTime, server_default=func.now())

    policy = relationship("Policy", back_populates="matches")
    product = relationship("Product", back_populates="matches")

    __table_args__ = (
        UniqueConstraint("policy_id", "product_id", name="uq_policy_product"),
    )

    def __repr__(self):
        return f"<Match(policy={self.policy_id}, product={self.product_id}, score={self.relevance_score:.2f})>"
