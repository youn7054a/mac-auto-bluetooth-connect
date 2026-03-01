"""Gopher CRUD service."""

import json
from typing import Optional

from sqlalchemy.orm import Session

from app.models.gopher import Gopher, GopherCreate


class GopherService:
    """Service for Gopher CRUD operations."""

    def __init__(self, db: Session):
        self.db = db

    def create_gopher(self, gopher_data: GopherCreate) -> Gopher:
        """Create a new Gopher.

        Args:
            gopher_data: Gopher creation data

        Returns:
            Created Gopher instance
        """
        gopher = Gopher(
            name=gopher_data.name,
            categories=json.dumps(
                {k: v.model_dump() for k, v in gopher_data.categories.items()}
            ),
        )
        self.db.add(gopher)
        self.db.commit()
        self.db.refresh(gopher)
        return gopher

    def get_gopher(self, gopher_id: str) -> Optional[Gopher]:
        """Get a Gopher by ID.

        Args:
            gopher_id: The Gopher's unique identifier

        Returns:
            Gopher instance or None if not found
        """
        return self.db.query(Gopher).filter(Gopher.id == gopher_id).first()

    def list_gophers(self, limit: int = 50, offset: int = 0) -> list[Gopher]:
        """List all Gophers with pagination.

        Args:
            limit: Maximum number of Gophers to return
            offset: Number of Gophers to skip

        Returns:
            List of Gopher instances
        """
        return (
            self.db.query(Gopher)
            .order_by(Gopher.created_at.desc())
            .offset(offset)
            .limit(limit)
            .all()
        )

    def update_gopher(
        self,
        gopher_id: str,
        name: Optional[str] = None,
        categories: Optional[dict] = None,
    ) -> Optional[Gopher]:
        """Update a Gopher.

        Args:
            gopher_id: The Gopher's unique identifier
            name: Optional new name
            categories: Optional new categories

        Returns:
            Updated Gopher or None if not found
        """
        gopher = self.get_gopher(gopher_id)
        if not gopher:
            return None

        if name is not None:
            gopher.name = name
        if categories is not None:
            gopher.set_categories(categories)

        self.db.commit()
        self.db.refresh(gopher)
        return gopher

    def delete_gopher(self, gopher_id: str) -> bool:
        """Delete a Gopher.

        Args:
            gopher_id: The Gopher's unique identifier

        Returns:
            True if deleted, False if not found
        """
        gopher = self.get_gopher(gopher_id)
        if not gopher:
            return False

        self.db.delete(gopher)
        self.db.commit()
        return True

    def count_gophers(self) -> int:
        """Count total number of Gophers.

        Returns:
            Total count
        """
        return self.db.query(Gopher).count()
