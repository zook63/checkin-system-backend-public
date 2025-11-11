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
