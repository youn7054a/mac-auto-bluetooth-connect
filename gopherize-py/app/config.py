"""Configuration management for Gopherize.me."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""

    # App settings
    app_name: str = "Gopherize.me"
    debug: bool = False
    host: str = "0.0.0.0"
    port: int = 8080

    # Database
    database_url: str = "sqlite:///./gopherize.db"

    # Paths
    base_dir: Path = Path(__file__).parent.parent
    artwork_dir: Path = base_dir / "data" / "artwork"
    static_dir: Path = base_dir / "static"
    cache_dir: Path = base_dir / ".cache"

    # Cache settings
    cache_ttl: int = 3600  # 1 hour
    memory_cache_size: int = 1000
    disk_cache_size: int = 1024 * 1024 * 100  # 100MB

    # Image settings
    default_image_size: int = 500
    max_image_size: int = 2000
    image_format: str = "PNG"

    class Config:
        env_prefix = "GOPHERIZE_"
        env_file = ".env"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
