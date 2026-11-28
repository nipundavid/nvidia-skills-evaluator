# Sample Python API

A small FastAPI application used as a controlled repository fixture for skill-evaluation tests.

## Requirements
- Python 3.10+
- pip

## Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Run
```bash
uvicorn app.main:app --reload
```
The API is available at `http://127.0.0.1:8000`; interactive documentation is at `/docs`.

## Test
```bash
pytest
```

## Project structure
- `app/main.py`: creates the FastAPI application and registers routes.
- `app/auth.py`: validates the sample bearer token and provides the current-user dependency.
- `app/users.py`: user endpoints and in-memory user data.
- `app/schemas.py`: request and response models.
- `tests/`: API and authentication tests.

## Authentication
The sample API uses a fixed development token (`sample-token`) for demonstration and testing only. It is not suitable for production use. Authenticated endpoints expect `Authorization: Bearer sample-token`.

## Data storage
User records are held in an in-memory list. Data resets whenever the application process restarts.
