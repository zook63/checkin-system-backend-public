# Check-in System — Backend API

Python / FastAPI backend for the Employee Check-in & Session Scheduling System.
Mirrors the data model of the frontend (employees, schedules, check-ins, reports)
with real authentication, role-based access, and schedule conflict detection.

## Stack

- **FastAPI** — web framework + automatic OpenAPI docs
- **SQLModel** (SQLAlchemy + Pydantic) — ORM and schemas
- **SQLite** by default (swap `DATABASE_URL` for PostgreSQL/MySQL in production)
- **PyJWT** — access + refresh tokens
- **bcrypt** — password hashing
- **pytest** + Starlette `TestClient` — unit/integration tests

## Project layout

```
app/
  main.py        FastAPI app + lifespan (table creation + demo seed)
  config.py      Settings (env / .env overridable)
  database.py    Engine + session dependency
  models.py      SQLModel tables: User, Schedule, Checkin, Activity
  schemas.py     Request/response models
  security.py    Password hashing + JWT helpers
  deps.py        get_current_user, require_role(...)
  services.py    Schedule conflict detection, time helpers
  seed.py        Demo accounts
  routers/       auth, users, schedules, checkins, reports
tests/           pytest suite (one file per router)
```

## Getting started

```bash
cd checkin-backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000
- Interactive docs: http://127.0.0.1:8000/docs

On first start the app creates the SQLite database and seeds demo accounts
(all password `password`): `morgan` (employer), `anna`, `ben`, `clara` (employees).

## Auth flow

1. `POST /auth/login` with `{ "username", "password" }` → `{ access_token, refresh_token }`
2. Send `Authorization: Bearer <access_token>` on protected requests
3. `POST /auth/refresh` with `{ "refresh_token" }` for a fresh pair
4. `GET /auth/me` returns the current user

## Endpoints

| Area      | Method & path                          | Notes                                   |
| --------- | -------------------------------------- | --------------------------------------- |
| Auth      | `POST /auth/login` `/refresh` `GET /me`| JWT                                     |
| Users     | `GET/POST /users`, `GET/PATCH/DELETE /users/{id}` | create/update/delete = employer only |
| Schedules | `GET/POST /schedules`, `PATCH/DELETE /schedules/{id}` | overlap conflict detection (409) |
| Check-ins | `POST /checkins/check-in` `/check-out`, `GET /checkins` `/checkins/open` | one open check-in per employee |
| Reports   | `GET /reports/summary?days=7\|30\|90`  | employer only                           |

## Running the tests

```bash
pip install -r requirements.txt
pytest
```

Tests run against an isolated in-memory SQLite database (no server or seed data
needed) using FastAPI dependency overrides.
