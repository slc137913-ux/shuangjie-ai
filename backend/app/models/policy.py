"""Policy ORM model — represents a government policy document."""

from sqlalchemy import Column, Integer, String, Text, Date, DateTime, func
from sqlalchemy.orm import relationship
from app.database import Base


class Policy(Base):
    __tablename__ = "policies"

    id = Column(Integer, primary_key=True)
    title = Column(String(500), nullable=False, index=True)
    issuing_body = Column(String(200), nullable=False, index=True)
    publish_date = Column(Date, nullable=False, index=True)
    content = Column(Text, nullable=False)
    summary = Column(Text, nullable=True)
    source_url = Column(String(1000), nullable=False)
    category = Column(String(100), nullable=True, index=True)
    raw_html_hash = Column(String(64), unique=True, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

    matches = relationship("PolicyProductMatch", back_populates="policy", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Policy(id={self.id}, title='{self.title[:50]}')>"
