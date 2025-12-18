from contextlib import asynccontextmanager

from fastapi import FastAPI

from .config import settings
from .database import init_db
from .routers import auth, checkins, reports, schedules, users
from .seed import seed_demo


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    if settings.seed_on_startup:
        seed_demo()
    yield


app = FastAPI(
    title="Check-in System API",
    version="1.0.0",
    description="Employee check-in & session scheduling backend (FastAPI + SQLModel).",
    lifespan=lifespan,
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(schedules.router)
app.include_router(checkins.router)
app.include_router(reports.router)


@app.get("/health", tags=["health"])
def health() -> dict:
    return {"status": "ok"}
