# Gopherize.me - Python Migration

Create your own unique Gopher avatar!

This is a Python migration of [Gopherize.me](https://gopherize.me), originally written in Go.

## Tech Stack

| Component | Original (Go) | Python Migration |
|-----------|--------------|------------------|
| Backend | gorilla/mux + App Engine | **FastAPI** |
| Frontend | jQuery + Bootstrap | **NiceGUI** |
| Database | Cloud Datastore | **SQLite + SQLAlchemy** |
| Image Processing | image/draw | **Pillow** |
| Caching | Memcache | **cachetools + diskcache** |

## Project Structure

```
gopherize-py/
├── app/
│   ├── main.py              # FastAPI + NiceGUI app
│   ├── config.py            # Configuration management
│   ├── database.py          # SQLAlchemy setup
│   ├── models/
│   │   └── gopher.py        # Gopher model
│   ├── api/
│   │   ├── artwork.py       # /api/artwork endpoints
│   │   ├── render.py        # /api/render.png endpoint
│   │   └── gophers.py       # /save, /gopher/{id} endpoints
│   ├── services/
│   │   ├── artwork.py       # Artwork scanning service
│   │   ├── renderer.py      # Pillow image compositing
│   │   ├── gopher_service.py # CRUD operations
│   │   └── cache.py         # Hybrid caching
│   └── ui/pages/
│       ├── home.py          # Main customization page
│       ├── gopher_view.py   # View saved Gopher
│       └── gallery.py       # Gopher gallery
├── data/artwork/            # Artwork images (PNG layers)
├── static/                  # Static files
├── run.py                   # Entry point
└── pyproject.toml           # Dependencies
```

## Installation

```bash
# Clone the repository
cd gopherize-py

# Install dependencies
pip install -e .

# Or with dev dependencies
pip install -e ".[dev]"
```

## Running

```bash
# Run the application
python run.py

# Or using the installed command
gopherize
```

Open http://localhost:8080 in your browser.

## API Endpoints

### Artwork
- `GET /api/artwork` - Get all artwork categories and items
- `GET /api/artwork/{category}` - Get items for a category
- `GET /api/artwork/{category}/{item}` - Get colors for an item

### Render
- `GET /api/render.png?images=...&size=...` - Render Gopher image
- `GET /api/render/preview?images=...` - Render preview thumbnail

### Gophers
- `POST /save` - Save a new Gopher
- `GET /gopher/{id}` - Get a saved Gopher
- `GET /gophers` - List all Gophers
- `DELETE /gopher/{id}` - Delete a Gopher

## Configuration

Environment variables (prefix with `GOPHERIZE_`):

| Variable | Default | Description |
|----------|---------|-------------|
| `DEBUG` | `false` | Enable debug mode |
| `HOST` | `0.0.0.0` | Server host |
| `PORT` | `8080` | Server port |
| `DATABASE_URL` | `sqlite:///./gopherize.db` | Database URL |

## Adding Artwork

Place PNG images in the `data/artwork/` directory:

```
data/artwork/
├── body/
│   └── default/
│       ├── blue.png
│       ├── pink.png
│       └── green.png
├── eyes/
│   ├── normal.png
│   └── happy.png
└── mouth/
    ├── smile.png
    └── grin.png
```

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black app/
ruff check app/ --fix
```

## License

MIT
