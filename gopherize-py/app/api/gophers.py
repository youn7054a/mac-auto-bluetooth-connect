"""Gopher CRUD API endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.gopher import Gopher, GopherCreate, GopherResponse
from app.services.gopher_service import GopherService

router = APIRouter()


def get_gopher_service(db: Session = Depends(get_db)) -> GopherService:
    """Get Gopher service with database session."""
    return GopherService(db)


@router.post("/save", response_model=GopherResponse)
async def save_gopher(
    gopher_data: GopherCreate,
    service: GopherService = Depends(get_gopher_service),
):
    """Save a new Gopher configuration.

    Args:
        gopher_data: Gopher configuration including name and selected categories

    Returns:
        Created Gopher with ID and image URL
    """
    try:
        gopher = service.create_gopher(gopher_data)
        return GopherResponse(
            id=gopher.id,
            name=gopher.name,
            categories=gopher.get_categories(),
            created_at=gopher.created_at,
            image_url=f"/api/render.png?images={_build_image_query(gopher.get_categories())}",
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/gopher/{gopher_id}", response_model=GopherResponse)
async def get_gopher(
    gopher_id: str,
    service: GopherService = Depends(get_gopher_service),
):
    """Get a saved Gopher by ID.

    Args:
        gopher_id: The Gopher's unique identifier
    """
    gopher = service.get_gopher(gopher_id)
    if not gopher:
        raise HTTPException(status_code=404, detail="Gopher not found")

    return GopherResponse(
        id=gopher.id,
        name=gopher.name,
        categories=gopher.get_categories(),
        created_at=gopher.created_at,
        image_url=f"/api/render.png?images={_build_image_query(gopher.get_categories())}",
    )


@router.get("/gophers")
async def list_gophers(
    limit: int = 50,
    offset: int = 0,
    service: GopherService = Depends(get_gopher_service),
):
    """List all saved Gophers.

    Args:
        limit: Maximum number of Gophers to return
        offset: Number of Gophers to skip
    """
    gophers = service.list_gophers(limit=limit, offset=offset)
    return [
        GopherResponse(
            id=g.id,
            name=g.name,
            categories=g.get_categories(),
            created_at=g.created_at,
            image_url=f"/api/render.png?images={_build_image_query(g.get_categories())}",
        )
        for g in gophers
    ]


@router.delete("/gopher/{gopher_id}")
async def delete_gopher(
    gopher_id: str,
    service: GopherService = Depends(get_gopher_service),
):
    """Delete a saved Gopher.

    Args:
        gopher_id: The Gopher's unique identifier
    """
    success = service.delete_gopher(gopher_id)
    if not success:
        raise HTTPException(status_code=404, detail="Gopher not found")
    return {"message": "Gopher deleted successfully"}


def _build_image_query(categories: dict) -> str:
    """Build image query string from categories."""
    parts = []
    for cat_name, cat_data in sorted(categories.items()):
        if isinstance(cat_data, dict):
            item = cat_data.get("item", "")
            color = cat_data.get("color", "")
            if color:
                parts.append(f"{cat_name}/{item}/{color}")
            else:
                parts.append(f"{cat_name}/{item}")
        else:
            parts.append(f"{cat_name}/{cat_data}")
    return ",".join(parts)
