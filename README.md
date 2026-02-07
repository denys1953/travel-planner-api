# Travel Planner API

A RESTful API for managing travel projects, places to visit (integrated with Art Institute of Chicago API), and notes. Built as a part of a Python Engineer test assessment.

## Features

- **Travel Project Management**: Full CRUD operations for travel projects.
- **Places Integration**: Add and validate places using the [Art Institute of Chicago API](https://api.artic.edu/docs/#collections).
- **Business Logic & Validations**:
    - Projects are automatically marked as **completed** when all included places are marked as **visited**.
    - Projects **cannot be deleted** if any of their places have already been visited.
    - Limits: Maximum 10 places per project.
    - Consistency: Prevents adding the same external place to the same project twice.
- **Modern Architecture**: Clean separation of concerns with a dedicated service layer (Thin Routers approach).
- **Developer Experience**: Docker support with auto-reload and full Swagger documentation.

## Tech Stack

- **Python 3.12+**
- **FastAPI** - High-performance web framework.
- **SQLModel** - Modern ORM combining SQLAlchemy and Pydantic.
- **SQLite** - Lightweight relational database.
- **httpx** - Async HTTP client for external API requests.
- **Docker & Docker Compose** - Containerization and orchestration.
- **uv** - Extremely fast Python package installer and resolver.

## Project Structure

```text
travel-planner/
├── app/
│   ├── main.py          # FastAPI entry point & Healthcheck
│   ├── router.py        # API route handlers (Thin Routers)
│   ├── services.py      # Business logic and DB operations
│   ├── models.py        # SQLModel database & Pydantic schemas
│   ├── database.py      # Engine and session configuration
│   ├── integrations.py  # Third-party API clients (Art Institute)
│   └── config.py        # Environment settings
├── Dockerfile           # Docker image configuration
├── docker-compose.yml   # Local development environment
├── pyproject.toml       # Dependencies and project metadata
└── README.md            # Documentation
```

## Getting Started

### Using Docker (Recommended)

1. **Clone the repository**
2. **Start the containers**:
   ```bash
   docker-compose up --build
   ```
   The API will be available at `http://localhost:8000`.

### Local Setup (without Docker)

1. **Prerequisites**: [Install uv](https://github.com/astral-sh/uv).
2. **Install dependencies**:
   ```bash
   uv sync
   ```
3. **Run the application**:
   ```bash
   uv run uvicorn app.main:app --reload
   ```

## API Documentation

The API includes built-in interactive documentation. Once the server is running, you can access:

- **Swagger UI (Interactive Docs)**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **Health Check**: `http://localhost:8000/health`

## API Endpoints

### Projects (`tags: Projects`)
- `GET /projects` - List all projects (supports `offset` and `limit` pagination).
- `POST /projects` - Create a new project (can include `initial_places`).
- `GET /projects/{id}` - Get project details with all its places.
- `PATCH /projects/{id}` - Update project name, description, or start date.
- `DELETE /projects/{id}` - Remove a project (if no places are visited).

### Places (`tags: Places`)
- `GET /projects/{id}/places` - List all places in a project.
- `POST /projects/{id}/places` - Add a place to a project (validates via Art Institute API).
- `GET /projects/{id}/places/{place_id}` - Get details of a single place (supports internal ID or external_id).
- `PATCH /projects/{id}/places/{place_id}` - Update notes or mark a place as `visited`.

## Example Requests

### Create a Project with Places
```bash
curl -X 'POST' \
  'http://localhost:8000/projects' \
  -H 'Content-Type: application/json' \
  -d '{
    "name": "Art Tour 2026",
    "description": "Visiting Chicago museums",
    "initial_places": [
      {"external_id": 27992, "notes": "Main exhibition"}
    ]
  }'
```

### Add a Place to Existing Project
```bash
curl -X 'POST' \
  'http://localhost:8000/projects/1/places' \
  -H 'Content-Type: application/json' \
  -d '{
    "external_id": 16545,
    "notes": "Must see!"
  }'
```

## Environment Variables

The application uses `pydantic-settings` to manage configuration. Default values are provided in `app/config.py`.

To override settings:
1. Copy `.env.example` to `.env`.
2. Update the values in `.env` as needed.

- `DATABASE_URL`: Connection string (default: `sqlite:///./travel.db`).
- `ART_API_URL`: Base URL for Art Institute API.
