from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from ..database import get_session
from ..deps import get_current_user
from ..models import ROLE_EMPLOYER, Checkin, User
from ..schemas import CheckinCreate, CheckinRead

router = APIRouter(prefix="/checkins", tags=["checkins"])


def _open_checkin(session: Session, employee_id: int) -> Optional[Checkin]:
    return session.exec(
        select(Checkin).where(
            Checkin.employee_id == employee_id, Checkin.check_out == None  # noqa: E711
        )
    ).first()


def _resolve_employee_id(data: CheckinCreate, user: User) -> int:
    if data.employee_id is not None and data.employee_id != user.id:
        if user.role != ROLE_EMPLOYER:
            raise HTTPException(
                status_code=403, detail="You can only check in for yourself"
            )
        return data.employee_id
    return user.id


@router.get("", response_model=list[CheckinRead])
def list_checkins(
    employee_id: Optional[int] = None,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> list[Checkin]:
    stmt = select(Checkin)
    if user.role != ROLE_EMPLOYER:
        stmt = stmt.where(Checkin.employee_id == user.id)
    elif employee_id is not None:
        stmt = stmt.where(Checkin.employee_id == employee_id)
    return session.exec(stmt.order_by(Checkin.check_in.desc())).all()


@router.get("/open", response_model=Optional[CheckinRead])
def open_checkin(
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> Optional[Checkin]:
    return _open_checkin(session, user.id)


@router.post("/check-in", response_model=CheckinRead, status_code=status.HTTP_201_CREATED)
def check_in(
    data: CheckinCreate = CheckinCreate(),
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> Checkin:
    employee_id = _resolve_employee_id(data, user)
    if _open_checkin(session, employee_id) is not None:
        raise HTTPException(status_code=409, detail="There is already an open check-in")
    checkin = Checkin(employee_id=employee_id, check_in=datetime.utcnow())
    session.add(checkin)
    session.commit()
    session.refresh(checkin)
    return checkin


@router.post("/check-out", response_model=CheckinRead)
def check_out(
    data: CheckinCreate = CheckinCreate(),
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> Checkin:
    employee_id = _resolve_employee_id(data, user)
    checkin = _open_checkin(session, employee_id)
    if checkin is None:
        raise HTTPException(status_code=409, detail="No open check-in to close")
    checkin.check_out = datetime.utcnow()
    session.add(checkin)
    session.commit()
    session.refresh(checkin)
    return checkin
