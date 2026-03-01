"""Gopher view page - Display a saved Gopher."""

import httpx
from nicegui import ui


async def fetch_gopher(gopher_id: str) -> dict | None:
    """Fetch Gopher data from API."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"http://localhost:8080/gopher/{gopher_id}")
            if response.status_code == 200:
                return response.json()
    except Exception:
        pass
    return None


def render(gopher_id: str):
    """Render the Gopher view page."""

    async def load_gopher():
        gopher = await fetch_gopher(gopher_id)
        if gopher:
            display_gopher(gopher)
        else:
            display_not_found()

    def display_gopher(gopher: dict):
        """Display Gopher details."""
        content.clear()
        with content:
            with ui.card().classes("max-w-2xl mx-auto p-6"):
                # Gopher image
                ui.image(gopher["image_url"]).classes("w-64 h-64 mx-auto")

                # Name
                name = gopher.get("name") or "Unnamed Gopher"
                ui.label(name).classes("text-2xl font-bold text-center mt-4")

                # Created date
                created = gopher.get("created_at", "Unknown")
                ui.label(f"Created: {created}").classes("text-gray-500 text-center")

                # Actions
                with ui.row().classes("justify-center gap-4 mt-6"):
                    ui.button(
                        "Download",
                        on_click=lambda: ui.download(
                            f"{gopher['image_url']}&size=1000", f"{name}.png"
                        ),
                    ).props("color=primary")

                    ui.button(
                        "Share",
                        on_click=lambda: copy_link(gopher_id),
                    ).props("color=secondary")

                    ui.link("Create New", "/").classes(
                        "px-4 py-2 bg-gray-200 rounded hover:bg-gray-300"
                    )

    def display_not_found():
        """Display not found message."""
        content.clear()
        with content:
            with ui.card().classes("max-w-md mx-auto p-6 text-center"):
                ui.label("Gopher Not Found").classes("text-2xl font-bold text-red-500")
                ui.label("The Gopher you're looking for doesn't exist.").classes(
                    "text-gray-600 mt-2"
                )
                ui.link("Create a New Gopher", "/").classes("text-blue-500 mt-4 block")

    def copy_link(gopher_id: str):
        """Copy share link to clipboard."""
        link = f"/gopher/{gopher_id}"
        ui.run_javascript(f'navigator.clipboard.writeText(window.location.origin + "{link}")')
        ui.notify("Link copied to clipboard!", type="positive")

    # Page layout
    with ui.column().classes("w-full max-w-4xl mx-auto p-4"):
        ui.label("Gopherize.me").classes("text-3xl font-bold text-center mb-6")

        content = ui.column().classes("w-full")

        # Load Gopher data
        ui.timer(0.1, load_gopher, once=True)
