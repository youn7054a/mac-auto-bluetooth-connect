"""Gopher image renderer using Pillow."""

from io import BytesIO
from pathlib import Path
from typing import Optional, Union

from PIL import Image

from app.config import get_settings
from app.services.cache import cached, get_cache

settings = get_settings()


class GopherRenderer:
    """Service for rendering Gopher images by compositing layers."""

    def __init__(self, artwork_dir: Optional[Path] = None):
        self.artwork_dir = artwork_dir or settings.artwork_dir

    def render(
        self,
        layers: list[str],
        size: int = 500,
        background: Optional[tuple[int, int, int, int]] = None,
    ) -> Image.Image:
        """Render a Gopher by compositing image layers.

        Args:
            layers: List of layer paths (e.g., ["body/default/blue", "eyes/normal"])
            size: Output image size (square)
            background: Optional RGBA background color

        Returns:
            Composited PIL Image
        """
        # Create base image
        if background:
            result = Image.new("RGBA", (size, size), background)
        else:
            result = Image.new("RGBA", (size, size), (0, 0, 0, 0))

        # Composite each layer
        for layer_path in layers:
            layer_image = self._load_layer(layer_path, size)
            if layer_image:
                result = Image.alpha_composite(result, layer_image)

        return result

    @cached(lambda self, layer_path, size: f"layer:{layer_path}:{size}")
    def _load_layer(self, layer_path: str, size: int) -> Optional[Image.Image]:
        """Load and resize a layer image.

        Args:
            layer_path: Path relative to artwork dir (e.g., "body/default/blue")
            size: Target size for the layer

        Returns:
            Resized RGBA Image or None if not found
        """
        # Try different file extensions
        possible_paths = [
            self.artwork_dir / f"{layer_path}.png",
            self.artwork_dir / layer_path / "default.png",
        ]

        for path in possible_paths:
            if path.exists():
                try:
                    img = Image.open(path)
                    img = img.convert("RGBA")

                    # Resize to target size
                    if img.size != (size, size):
                        img = img.resize((size, size), Image.Resampling.LANCZOS)

                    return img
                except Exception:
                    continue

        return None

    def render_to_bytes(
        self,
        layers: list[str],
        size: int = 500,
        format: str = "PNG",
    ) -> bytes:
        """Render Gopher and return as bytes.

        Args:
            layers: List of layer paths
            size: Output image size
            format: Image format (PNG, JPEG, etc.)

        Returns:
            Image as bytes
        """
        img = self.render(layers, size)
        buffer = BytesIO()
        img.save(buffer, format=format)
        return buffer.getvalue()

    def render_thumbnail(
        self,
        layers: list[str],
        size: int = 100,
    ) -> Image.Image:
        """Render a small thumbnail preview.

        Args:
            layers: List of layer paths
            size: Thumbnail size (default 100px)

        Returns:
            Thumbnail Image
        """
        return self.render(layers, size)

    def create_download_image(
        self,
        layers: list[str],
        size: int = 1000,
        background_color: Optional[str] = None,
    ) -> bytes:
        """Create a high-resolution download image.

        Args:
            layers: List of layer paths
            size: Output size (default 1000px for high quality)
            background_color: Optional hex color for background

        Returns:
            PNG image as bytes
        """
        background = None
        if background_color:
            background = self._hex_to_rgba(background_color)

        img = self.render(layers, size, background=background)
        buffer = BytesIO()
        img.save(buffer, format="PNG", optimize=True)
        return buffer.getvalue()

    def _hex_to_rgba(self, hex_color: str) -> tuple[int, int, int, int]:
        """Convert hex color to RGBA tuple."""
        hex_color = hex_color.lstrip("#")
        if len(hex_color) == 6:
            r = int(hex_color[0:2], 16)
            g = int(hex_color[2:4], 16)
            b = int(hex_color[4:6], 16)
            return (r, g, b, 255)
        elif len(hex_color) == 8:
            r = int(hex_color[0:2], 16)
            g = int(hex_color[2:4], 16)
            b = int(hex_color[4:6], 16)
            a = int(hex_color[6:8], 16)
            return (r, g, b, a)
        return (255, 255, 255, 255)
