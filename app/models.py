from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel

# Roles supported by the system.
ROLE_EMPLOYEE = "employee"
ROLE_EMPLOYER = "employer"
ROLES = {ROLE_EMPLOYEE, ROLE_EMPLOYER}


def _utcnow() -> datetime:
    return datetime.utcnow()


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    username: str = Field(index=True, unique=True)
    password_hash: str
    role: str = Field(default=ROLE_EMPLOYEE)
    department: Optional[str] = None
    title: Optional[str] = None
    created_at: datetime = Field(default_factory=_utcnow)


class Schedule(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    employee_id: int = Field(foreign_key="user.id", index=True)
    title: str
    patient: Optional[str] = None
    notes: str = ""
    start: datetime
    end: datetime
    created_at: datetime = Field(default_factory=_utcnow)


class Checkin(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    employee_id: int = Field(foreign_key="user.id", index=True)
    check_in: datetime = Field(default_factory=_utcnow)
    check_out: Optional[datetime] = None
    created_at: datetime = Field(default_factory=_utcnow)


class Activity(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    type: str
    message: str
    employee_id: Optional[int] = Field(default=None, foreign_key="user.id")
    at: datetime = Field(default_factory=_utcnow)
