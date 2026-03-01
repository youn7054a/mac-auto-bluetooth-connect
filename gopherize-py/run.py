#!/usr/bin/env python3
"""Entry point for running the Gopherize.me application."""

import uvicorn

from app.config import get_settings
from app.database import init_db


def main():
    """Run the application."""
    settings = get_settings()

    # Ensure directories exist
    settings.artwork_dir.mkdir(parents=True, exist_ok=True)
    settings.static_dir.mkdir(parents=True, exist_ok=True)
    settings.cache_dir.mkdir(parents=True, exist_ok=True)

    # Initialize database
    init_db()

    # Run with NiceGUI
    from app.main import run

    run()


if __name__ == "__main__":
    main()
