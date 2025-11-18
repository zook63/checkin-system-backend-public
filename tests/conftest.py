import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.database import get_session
from app.main import app
from app.models import ROLE_EMPLOYEE, ROLE_EMPLOYER, User
from app.security import create_access_token, hash_password


@pytest.fixture(name="session")
def session_fixture():
    # In-memory SQLite shared across connections via a static pool.
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


@pytest.fixture(name="client")
def client_fixture(session):
    def get_session_override():
        return session

    app.dependency_overrides[get_session] = get_session_override
    # Note: TestClient is NOT used as a context manager, so app lifespan
    # (real DB init + demo seed) does not run — tests stay isolated.
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()


def _make_user(session, *, name, username, role, password="password"):
    user = User(
        name=name,
        username=username,
        password_hash=hash_password(password),
        role=role,
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@pytest.fixture
def employer(session):
    return _make_user(session, name="Morgan", username="morgan", role=ROLE_EMPLOYER)


@pytest.fixture
def employee(session):
    return _make_user(session, name="Anna", username="anna", role=ROLE_EMPLOYEE)


def auth_headers(user) -> dict:
    token = create_access_token(user.id, user.role)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def employer_headers(employer):
    return auth_headers(employer)


@pytest.fixture
def employee_headers(employee):
    return auth_headers(employee)
