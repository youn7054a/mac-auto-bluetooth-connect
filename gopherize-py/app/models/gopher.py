"""Gopher model for storing saved Gopher configurations."""

import json
import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field
from sqlalchemy import Column, DateTime, String, Text
from sqlalchemy.sql import func

from app.database import Base


class Gopher(Base):
    """SQLAlchemy model for Gopher."""

    __tablename__ = "gophers"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), nullable=True)
    categories = Column(Text, nullable=False)  # JSON string of selected categories
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

    def get_categories(self) -> dict:
        """Get categories as dictionary."""
        return json.loads(self.categories) if self.categories else {}

    def set_categories(self, categories: dict):
        """Set categories from dictionary."""
        self.categories = json.dumps(categories)


class GopherCategory(BaseModel):
    """Pydantic model for a single category selection."""

    category: str
    item: str
    color: Optional[str] = None


class GopherConfig(BaseModel):
    """Pydantic model for Gopher configuration."""

    id: Optional[str] = None
    name: Optional[str] = None
    categories: dict[str, GopherCategory] = Field(default_factory=dict)
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class GopherCreate(BaseModel):
    """Pydantic model for creating a Gopher."""

    name: Optional[str] = None
    categories: dict[str, GopherCategory]


class GopherResponse(BaseModel):
    """Pydantic model for Gopher response."""

    id: str
    name: Optional[str] = None
    categories: dict
    created_at: datetime
    image_url: str

    class Config:
        from_attributes = True
