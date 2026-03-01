"""Artwork API endpoints."""

from fastapi import APIRouter, HTTPException

from app.services.artwork import ArtworkService

router = APIRouter()
artwork_service = ArtworkService()


@router.get("/artwork")
async def get_artwork():
    """Get available artwork categories and items.

    Returns a hierarchical structure of categories with their items.
    """
    try:
        artwork = artwork_service.get_artwork_catalog()
        return artwork
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/artwork/{category}")
async def get_category_items(category: str):
    """Get items for a specific category.

    Args:
        category: The category name (e.g., 'body', 'eyes', 'mouth')
    """
    try:
        items = artwork_service.get_category_items(category)
        if not items:
            raise HTTPException(status_code=404, detail=f"Category '{category}' not found")
        return items
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/artwork/{category}/{item}")
async def get_item_colors(category: str, item: str):
    """Get available colors for a specific item.

    Args:
        category: The category name
        item: The item name
    """
    try:
        colors = artwork_service.get_item_colors(category, item)
        return {"colors": colors}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
