from datetime import datetime
from typing import Optional

from pydantic import BaseModel


# ---- Auth ----
class LoginRequest(BaseModel):
    username: str
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


# ---- Users ----
class UserCreate(BaseModel):
    name: str
    username: str
    password: str
    role: str = "employee"
    department: Optional[str] = None
    title: Optional[str] = None


class UserUpdate(BaseModel):
    name: Optional[str] = None
    password: Optional[str] = None
    role: Optional[str] = None
    department: Optional[str] = None
    title: Optional[str] = None


class UserRead(BaseModel):
    id: int
    name: str
    username: str
    role: str
    department: Optional[str] = None
    title: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


# ---- Schedules ----
class ScheduleCreate(BaseModel):
    employee_id: int
    title: str
    patient: Optional[str] = None
    notes: str = ""
    start: datetime
    end: datetime


class ScheduleUpdate(BaseModel):
    title: Optional[str] = None
    patient: Optional[str] = None
    notes: Optional[str] = None
    start: Optional[datetime] = None
    end: Optional[datetime] = None


class ScheduleRead(BaseModel):
    id: int
    employee_id: int
    title: str
    patient: Optional[str] = None
    notes: str
    start: datetime
    end: datetime
    created_at: datetime

    model_config = {"from_attributes": True}


# ---- Check-ins ----
class CheckinCreate(BaseModel):
    employee_id: Optional[int] = None


class CheckinRead(BaseModel):
    id: int
    employee_id: int
    check_in: datetime
    check_out: Optional[datetime] = None

    model_config = {"from_attributes": True}


# ---- Reports ----
class EmployeeSummary(BaseModel):
    employee_id: int
    name: str
    scheduled_minutes: int
    checkin_count: int
    worked_minutes: int


class DailyPoint(BaseModel):
    date: str
    checkins: int
    scheduled_minutes: int


class ReportSummary(BaseModel):
    range_days: int
    employees: list[EmployeeSummary]
    daily: list[DailyPoint]
