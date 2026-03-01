"""Main FastAPI + NiceGUI application."""

import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from nicegui import app as nicegui_app
from nicegui import ui

from app.api import artwork, gophers, render
from app.config import get_settings
from app.database import init_db
from app.ui.pages import gallery, gopher_view, home

settings = get_settings()

# Create FastAPI app
fastapi_app = FastAPI(
    title=settings.app_name,
    description="Create your own unique Gopher avatar",
    version="1.0.0",
)

# Mount static files
if settings.static_dir.exists():
    fastapi_app.mount("/static", StaticFiles(directory=str(settings.static_dir)), name="static")

# Include API routers
fastapi_app.include_router(artwork.router, prefix="/api", tags=["artwork"])
fastapi_app.include_router(render.router, prefix="/api", tags=["render"])
fastapi_app.include_router(gophers.router, tags=["gophers"])


@fastapi_app.on_event("startup")
async def startup():
    """Initialize database on startup."""
    init_db()


# NiceGUI pages
@ui.page("/")
def index():
    """Main page for Gopher customization."""
    home.render()


@ui.page("/gopher/{gopher_id}")
def view_gopher(gopher_id: str):
    """View a saved Gopher."""
    gopher_view.render(gopher_id)


@ui.page("/gallery")
def view_gallery():
    """View gallery of saved Gophers."""
    gallery.render()


def run():
    """Run the application."""
    # Initialize NiceGUI with FastAPI
    ui.run_with(
        fastapi_app,
        title=settings.app_name,
        favicon="🐹",
        dark=None,  # Auto dark mode
    )


if __name__ == "__main__":
    uvicorn.run(
        "app.main:fastapi_app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )
