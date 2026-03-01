"""Gallery page - Display all saved Gophers."""

import httpx
from nicegui import ui


async def fetch_gophers(limit: int = 50, offset: int = 0) -> list:
    """Fetch Gophers from API."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"http://localhost:8080/gophers?limit={limit}&offset={offset}"
            )
            if response.status_code == 200:
                return response.json()
    except Exception:
        pass
    return []


def render():
    """Render the gallery page."""
    current_page = 0
    page_size = 20

    async def load_gophers():
        gophers = await fetch_gophers(limit=page_size, offset=current_page * page_size)
        display_gophers(gophers)

    def display_gophers(gophers: list):
        """Display Gopher gallery."""
        gallery_grid.clear()
        with gallery_grid:
            if not gophers:
                ui.label("No Gophers yet! Be the first to create one.").classes(
                    "text-gray-500 text-center col-span-full"
                )
                return

            for gopher in gophers:
                with ui.card().classes("cursor-pointer hover:shadow-lg").on(
                    "click", lambda g=gopher: ui.navigate.to(f"/gopher/{g['id']}")
                ):
                    # Thumbnail
                    ui.image(f"{gopher['image_url']}&size=150").classes("w-32 h-32")

                    # Name
                    name = gopher.get("name") or "Unnamed"
                    ui.label(name).classes("text-sm font-medium text-center truncate w-32")

    async def next_page():
        nonlocal current_page
        current_page += 1
        await load_gophers()

    async def prev_page():
        nonlocal current_page
        if current_page > 0:
            current_page -= 1
            await load_gophers()

    # Page layout
    with ui.column().classes("w-full max-w-6xl mx-auto p-4"):
        # Header
        with ui.row().classes("w-full justify-between items-center mb-6"):
            ui.label("Gopher Gallery").classes("text-3xl font-bold")
            ui.link("Create New", "/").classes(
                "px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600"
            )

        # Gallery grid
        gallery_grid = ui.row().classes(
            "flex-wrap gap-4 justify-center"
        )

        # Pagination
        with ui.row().classes("w-full justify-center gap-4 mt-6"):
            ui.button("Previous", on_click=prev_page).props("outline")
            ui.button("Next", on_click=next_page).props("outline")

        # Load initial data
        ui.timer(0.1, load_gophers, once=True)
