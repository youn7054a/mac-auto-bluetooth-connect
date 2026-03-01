"""Render API endpoints for generating Gopher images."""

from io import BytesIO
from typing import Optional

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse

from app.services.renderer import GopherRenderer

router = APIRouter()
renderer = GopherRenderer()


@router.get("/render.png")
async def render_gopher(
    images: str = Query(..., description="Comma-separated list of image paths"),
    size: Optional[int] = Query(500, ge=50, le=2000, description="Output image size"),
):
    """Render a Gopher image by compositing layers.

    Args:
        images: Comma-separated list of image layer paths (e.g., "body/blue,eyes/normal,mouth/smile")
        size: Output image size in pixels (square)

    Returns:
        PNG image
    """
    try:
        image_list = [img.strip() for img in images.split(",") if img.strip()]
        if not image_list:
            raise HTTPException(status_code=400, detail="No images specified")

        img = renderer.render(image_list, size=size)

        buffer = BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)

        return StreamingResponse(
            buffer,
            media_type="image/png",
            headers={
                "Cache-Control": "public, max-age=86400",
                "Content-Disposition": "inline; filename=gopher.png",
            },
        )
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/render/preview")
async def render_preview(
    images: str = Query(..., description="Comma-separated list of image paths"),
):
    """Render a small preview image.

    Same as /render.png but with fixed small size for previews.
    """
    try:
        image_list = [img.strip() for img in images.split(",") if img.strip()]
        if not image_list:
            raise HTTPException(status_code=400, detail="No images specified")

        img = renderer.render(image_list, size=150)

        buffer = BytesIO()
        img.save(buffer, format="PNG", optimize=True)
        buffer.seek(0)

        return StreamingResponse(
            buffer,
            media_type="image/png",
            headers={
                "Cache-Control": "public, max-age=3600",
            },
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
