# Corporate Event Management API

A REST API for Acme Corp to manage internal events and employee
registrations, built with FastAPI and PostgreSQL.

## Features

- Create, view, update and delete events
- Register employees, view registrations and cancel them
- Rules: no duplicate registration, no registration beyond capacity,
  no registration for a missing event
- Request validation with Pydantic
- Async database access with SQLAlchemy 2.0
- Interactive Swagger documentation

## Project structure

| File | Purpose |
|---|---|
| `main.py` | API endpoints and application startup |
| `services.py` | Business logic and database operations |
| `schemas.py` | Request validation and response schemas |
| `models.py` | Database tables |
| `db.py` | Database connection and sessions |

A request flows like this:
`main.py` → `schemas.py` (validate) → `services.py` → database.

## Installation

Requires Python 3.10+, Git and a PostgreSQL database.

```bash
git clone https://github.com/arzoo-sultan/event-management.git
cd event-management
python -m venv venv
venv\Scripts\activate        # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
```

## Database configuration

1. Create a PostgreSQL database, locally or online (for example, Neon).
2. Copy `.env.example` to `.env`.
3. Set your own connection string:

```text
DATABASE_URL=postgresql+asyncpg://USER:PASSWORD@HOST/DATABASE
```

For Neon, add `?ssl=require` at the end.

Tables are created automatically when the application starts.

## Run

```bash
uvicorn main:app --reload
```

Open http://127.0.0.1:8000/docs

## Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check the database connection |
| POST | `/events` | Create an event |
| GET | `/events` | List events |
| GET | `/events/{event_id}` | View one event |
| PUT | `/events/{event_id}` | Update an event |
| DELETE | `/events/{event_id}` | Delete an event and its registrations |
| POST | `/events/{event_id}/registrations` | Register an employee |
| GET | `/events/{event_id}/registrations` | List registrations |
| DELETE | `/registrations/{registration_id}` | Cancel a registration |

## Status codes

| Code | Meaning |
|---|---|
| 200 | Success |
| 201 | Created |
| 204 | Deleted |
| 404 | Event or registration not found |
| 409 | Duplicate registration or event full |
| 422 | Invalid input |