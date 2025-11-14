from sqlmodel import Session, select

from .database import engine
from .models import ROLE_EMPLOYEE, ROLE_EMPLOYER, User
from .security import hash_password

DEMO_USERS = [
    ("Morgan Reed", "morgan", ROLE_EMPLOYER, "Operations", "Operations Manager"),
    ("Anna Chen", "anna", ROLE_EMPLOYEE, "Therapy", "Senior Therapist"),
    ("Ben Patel", "ben", ROLE_EMPLOYEE, "Therapy", "Therapist"),
    ("Clara Diaz", "clara", ROLE_EMPLOYEE, "Wellness", "Wellness Coach"),
]


def seed_demo() -> None:
    """Insert demo accounts (all password 'password') if the table is empty."""
    with Session(engine) as session:
        if session.exec(select(User)).first() is not None:
            return
        for name, username, role, department, title in DEMO_USERS:
            session.add(
                User(
                    name=name,
                    username=username,
                    password_hash=hash_password("password"),
                    role=role,
                    department=department,
                    title=title,
                )
            )
        session.commit()
