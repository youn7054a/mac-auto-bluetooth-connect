"""Home page - Main Gopher customization interface."""

from nicegui import ui

from app.services.artwork import ArtworkService

artwork_service = ArtworkService()


def render():
    """Render the home page with Gopher customization UI."""
    # State for selected items
    selected = {}
    preview_url = "/api/render.png?images=body/default/blue"

    def update_preview():
        """Update preview image based on selections."""
        nonlocal preview_url
        parts = []
        for cat_name, selection in sorted(selected.items()):
            if selection.get("item"):
                item = selection["item"]
                color = selection.get("color")
                if color:
                    parts.append(f"{cat_name}/{item}/{color}")
                else:
                    parts.append(f"{cat_name}/{item}")
        if parts:
            preview_url = f"/api/render.png?images={','.join(parts)}"
            preview_image.set_source(preview_url)

    def select_item(category: str, item: str, colors: list):
        """Handle item selection."""
        selected[category] = {"item": item, "color": colors[0] if colors else None}
        update_preview()
        if colors:
            color_picker.clear()
            with color_picker:
                for color in colors:
                    ui.button(
                        color.title(),
                        on_click=lambda c=color: select_color(category, c),
                    ).classes("m-1")

    def select_color(category: str, color: str):
        """Handle color selection."""
        if category in selected:
            selected[category]["color"] = color
            update_preview()

    async def save_gopher():
        """Save current Gopher configuration."""
        if not selected:
            ui.notify("Please customize your Gopher first!", type="warning")
            return

        name = name_input.value or "Unnamed Gopher"
        categories = {}
        for cat, sel in selected.items():
            categories[cat] = {
                "category": cat,
                "item": sel["item"],
                "color": sel.get("color"),
            }

        # TODO: Make API call to save
        ui.notify(f"Gopher '{name}' saved!", type="positive")

    # Page layout
    with ui.column().classes("w-full max-w-6xl mx-auto p-4"):
        # Header
        ui.label("Gopherize.me").classes("text-4xl font-bold text-center mb-2")
        ui.label("Create your own unique Gopher avatar!").classes(
            "text-lg text-gray-600 text-center mb-6"
        )

        with ui.row().classes("w-full gap-8"):
            # Left side - Preview
            with ui.column().classes("w-1/3"):
                ui.label("Preview").classes("text-xl font-semibold mb-2")
                with ui.card().classes("p-4"):
                    preview_image = ui.image(preview_url).classes("w-full")

                # Save section
                ui.label("Save Your Gopher").classes("text-lg font-semibold mt-4 mb-2")
                name_input = ui.input(
                    label="Name",
                    placeholder="Enter a name for your Gopher",
                ).classes("w-full")
                ui.button("Save", on_click=save_gopher).classes("w-full mt-2").props(
                    "color=primary"
                )

                # Color picker
                ui.label("Colors").classes("text-lg font-semibold mt-4 mb-2")
                color_picker = ui.row().classes("flex-wrap")

            # Right side - Customization options
            with ui.column().classes("w-2/3"):
                ui.label("Customize").classes("text-xl font-semibold mb-2")

                catalog = artwork_service.get_artwork_catalog()

                for category in catalog["categories"]:
                    with ui.expansion(category["display_name"]).classes("w-full mb-2"):
                        with ui.row().classes("flex-wrap gap-2 p-2"):
                            for item in category["items"]:
                                with ui.card().classes("cursor-pointer hover:shadow-lg").on(
                                    "click",
                                    lambda i=item, c=category: select_item(
                                        c["name"], i["name"], i.get("colors", [])
                                    ),
                                ):
                                    ui.label(item["display_name"]).classes("text-sm font-medium")
                                    if item.get("colors"):
                                        ui.label(f"{len(item['colors'])} colors").classes(
                                            "text-xs text-gray-500"
                                        )

        # Footer links
        with ui.row().classes("w-full justify-center gap-4 mt-8"):
            ui.link("Gallery", "/gallery").classes("text-blue-500")
            ui.link("API Docs", "/docs").classes("text-blue-500")
