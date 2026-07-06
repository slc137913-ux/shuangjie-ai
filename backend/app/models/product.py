"""Product ORM model — represents a product with technical parameters."""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, func
from sqlalchemy.types import JSON
from sqlalchemy.orm import relationship
from app.database import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    name = Column(String(300), nullable=False)
    name_cn = Column(String(300), nullable=False)
    category = Column(String(100), nullable=True, index=True)
    technical_params = Column(JSON, nullable=True)
    certifications = Column(JSON, nullable=True)
    description = Column(Text, nullable=True)
    source_url = Column(String(1000), nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    company = relationship("Company", back_populates="products")
    matches = relationship("PolicyProductMatch", back_populates="product", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Product(id={self.id}, name_cn='{self.name_cn}')>"
