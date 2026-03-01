"""Artwork service for scanning and managing artwork assets."""

import re
from pathlib import Path
from typing import Optional

from app.config import get_settings
from app.services.cache import cached

settings = get_settings()


class ArtworkService:
    """Service for managing artwork assets."""

    # Category display order
    CATEGORY_ORDER = [
        "body",
        "face",
        "eyes",
        "nose",
        "mouth",
        "hair",
        "accessories",
        "hats",
        "glasses",
        "clothing",
        "items",
    ]

    def __init__(self, artwork_dir: Optional[Path] = None):
        self.artwork_dir = artwork_dir or settings.artwork_dir

    @cached(lambda self: "artwork_catalog")
    def get_artwork_catalog(self) -> dict:
        """Scan artwork directory and return catalog of available items.

        Returns:
            Dictionary with structure:
            {
                "categories": [
                    {
                        "name": "body",
                        "display_name": "Body",
                        "items": [
                            {
                                "name": "default",
                                "display_name": "Default",
                                "colors": ["blue", "pink", "green"],
                                "preview": "body/default/blue.png"
                            }
                        ]
                    }
                ]
            }
        """
        if not self.artwork_dir.exists():
            return {"categories": self._get_default_catalog()}

        categories = []

        for category_dir in sorted(self.artwork_dir.iterdir()):
            if not category_dir.is_dir() or category_dir.name.startswith("."):
                continue

            category = {
                "name": category_dir.name,
                "display_name": self._format_display_name(category_dir.name),
                "items": [],
            }

            for item_path in sorted(category_dir.iterdir()):
                if item_path.name.startswith("."):
                    continue

                if item_path.is_dir():
                    # Item with color variants
                    colors = self._get_colors(item_path)
                    if colors:
                        preview = f"{category_dir.name}/{item_path.name}/{colors[0]}.png"
                        category["items"].append(
                            {
                                "name": item_path.name,
                                "display_name": self._format_display_name(item_path.name),
                                "colors": colors,
                                "preview": preview,
                            }
                        )
                elif item_path.suffix.lower() == ".png":
                    # Single color item
                    item_name = item_path.stem
                    category["items"].append(
                        {
                            "name": item_name,
                            "display_name": self._format_display_name(item_name),
                            "colors": [],
                            "preview": f"{category_dir.name}/{item_path.name}",
                        }
                    )

            if category["items"]:
                categories.append(category)

        # Sort categories by predefined order
        categories.sort(key=lambda c: self._get_category_order(c["name"]))

        return {"categories": categories}

    def _get_default_catalog(self) -> list:
        """Return default catalog when no artwork directory exists."""
        return [
            {
                "name": "body",
                "display_name": "Body",
                "items": [
                    {
                        "name": "default",
                        "display_name": "Default",
                        "colors": ["blue", "pink", "purple", "yellow", "green"],
                        "preview": "body/default/blue.png",
                    }
                ],
            },
            {
                "name": "eyes",
                "display_name": "Eyes",
                "items": [
                    {
                        "name": "normal",
                        "display_name": "Normal",
                        "colors": [],
                        "preview": "eyes/normal.png",
                    },
                    {
                        "name": "happy",
                        "display_name": "Happy",
                        "colors": [],
                        "preview": "eyes/happy.png",
                    },
                ],
            },
            {
                "name": "mouth",
                "display_name": "Mouth",
                "items": [
                    {
                        "name": "smile",
                        "display_name": "Smile",
                        "colors": [],
                        "preview": "mouth/smile.png",
                    },
                    {
                        "name": "grin",
                        "display_name": "Grin",
                        "colors": [],
                        "preview": "mouth/grin.png",
                    },
                ],
            },
        ]

    def get_category_items(self, category: str) -> list:
        """Get items for a specific category."""
        catalog = self.get_artwork_catalog()
        for cat in catalog["categories"]:
            if cat["name"] == category:
                return cat["items"]
        return []

    def get_item_colors(self, category: str, item: str) -> list:
        """Get available colors for a specific item."""
        items = self.get_category_items(category)
        for i in items:
            if i["name"] == item:
                return i.get("colors", [])
        return []

    def _get_colors(self, item_dir: Path) -> list:
        """Get available colors from an item directory."""
        colors = []
        for color_file in sorted(item_dir.iterdir()):
            if color_file.suffix.lower() == ".png" and not color_file.name.startswith("."):
                colors.append(color_file.stem)
        return colors

    def _format_display_name(self, name: str) -> str:
        """Convert snake_case or kebab-case to Title Case."""
        # Replace underscores and hyphens with spaces
        name = re.sub(r"[-_]", " ", name)
        # Title case
        return name.title()

    def _get_category_order(self, category_name: str) -> int:
        """Get sort order for a category."""
        try:
            return self.CATEGORY_ORDER.index(category_name)
        except ValueError:
            return len(self.CATEGORY_ORDER)

    def get_image_path(self, category: str, item: str, color: Optional[str] = None) -> Path:
        """Get full path to an artwork image.

        Args:
            category: Category name (e.g., "body")
            item: Item name (e.g., "default")
            color: Optional color (e.g., "blue")

        Returns:
            Path to the image file
        """
        if color:
            return self.artwork_dir / category / item / f"{color}.png"
        return self.artwork_dir / category / f"{item}.png"
