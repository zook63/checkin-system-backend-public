from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from ..database import get_session
from ..deps import get_current_user, require_role
from ..models import ROLES, ROLE_EMPLOYER, User
from ..schemas import UserCreate, UserRead, UserUpdate
from ..security import hash_password

router = APIRouter(prefix="/users", tags=["users"])


def _normalize_username(username: str) -> str:
    return username.strip().lower()


@router.get("", response_model=list[UserRead])
def list_users(
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
) -> list[User]:
    return session.exec(select(User)).all()


@router.post("", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(
    data: UserCreate,
    session: Session = Depends(get_session),
    _: User = Depends(require_role(ROLE_EMPLOYER)),
) -> User:
    if data.role not in ROLES:
        raise HTTPException(status_code=422, detail=f"Invalid role: {data.role}")
    username = _normalize_username(data.username)
    existing = session.exec(select(User).where(User.username == username)).first()
    if existing is not None:
        raise HTTPException(status_code=409, detail="Username already exists")
    user = User(
        name=data.name,
        username=username,
        password_hash=hash_password(data.password),
        role=data.role,
        department=data.department,
        title=data.title,
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@router.get("/{user_id}", response_model=UserRead)
def get_user(
    user_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
) -> User:
    user = session.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.patch("/{user_id}", response_model=UserRead)
def update_user(
    user_id: int,
    data: UserUpdate,
    session: Session = Depends(get_session),
    _: User = Depends(require_role(ROLE_EMPLOYER)),
) -> User:
    user = session.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    if data.role is not None and data.role not in ROLES:
        raise HTTPException(status_code=422, detail=f"Invalid role: {data.role}")
    if data.name is not None:
        user.name = data.name
    if data.role is not None:
        user.role = data.role
    if data.department is not None:
        user.department = data.department
    if data.title is not None:
        user.title = data.title
    if data.password is not None:
        user.password_hash = hash_password(data.password)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(require_role(ROLE_EMPLOYER)),
) -> None:
    user = session.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    session.delete(user)
    session.commit()
