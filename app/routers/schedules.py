from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from ..database import get_session
from ..deps import get_current_user
from ..models import ROLE_EMPLOYER, Schedule, User
from ..schemas import ScheduleCreate, ScheduleRead, ScheduleUpdate
from ..services import find_schedule_conflict, to_naive_utc

router = APIRouter(prefix="/schedules", tags=["schedules"])


@router.get("", response_model=list[ScheduleRead])
def list_schedules(
    employee_id: Optional[int] = None,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> list[Schedule]:
    stmt = select(Schedule)
    # Employees only ever see their own schedules; employers may filter by id.
    if user.role != ROLE_EMPLOYER:
        stmt = stmt.where(Schedule.employee_id == user.id)
    elif employee_id is not None:
        stmt = stmt.where(Schedule.employee_id == employee_id)
    return session.exec(stmt.order_by(Schedule.start)).all()


@router.post("", response_model=ScheduleRead, status_code=status.HTTP_201_CREATED)
def create_schedule(
    data: ScheduleCreate,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> Schedule:
    if user.role != ROLE_EMPLOYER and data.employee_id != user.id:
        raise HTTPException(
            status_code=403, detail="You can only schedule sessions for yourself"
        )
    start = to_naive_utc(data.start)
    end = to_naive_utc(data.end)
    if start >= end:
        raise HTTPException(status_code=422, detail="End time must be after start time")
    conflict = find_schedule_conflict(session, data.employee_id, start, end)
    if conflict is not None:
        raise HTTPException(
            status_code=409,
            detail=f'Conflicts with "{conflict.title}" on this employee\'s calendar',
        )
    schedule = Schedule(
        employee_id=data.employee_id,
        title=data.title,
        patient=data.patient,
        notes=data.notes,
        start=start,
        end=end,
    )
    session.add(schedule)
    session.commit()
    session.refresh(schedule)
    return schedule


@router.patch("/{schedule_id}", response_model=ScheduleRead)
def update_schedule(
    schedule_id: int,
    data: ScheduleUpdate,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> Schedule:
    schedule = session.get(Schedule, schedule_id)
    if schedule is None:
        raise HTTPException(status_code=404, detail="Schedule not found")
    if user.role != ROLE_EMPLOYER and schedule.employee_id != user.id:
        raise HTTPException(status_code=403, detail="Not your schedule")

    new_start = to_naive_utc(data.start) if data.start is not None else schedule.start
    new_end = to_naive_utc(data.end) if data.end is not None else schedule.end
    if new_start >= new_end:
        raise HTTPException(status_code=422, detail="End time must be after start time")
    conflict = find_schedule_conflict(
        session, schedule.employee_id, new_start, new_end, ignore_id=schedule.id
    )
    if conflict is not None:
        raise HTTPException(
            status_code=409,
            detail=f'Conflicts with "{conflict.title}" on this employee\'s calendar',
        )

    if data.title is not None:
        schedule.title = data.title
    if data.patient is not None:
        schedule.patient = data.patient
    if data.notes is not None:
        schedule.notes = data.notes
    schedule.start = new_start
    schedule.end = new_end
    session.add(schedule)
    session.commit()
    session.refresh(schedule)
    return schedule


@router.delete("/{schedule_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_schedule(
    schedule_id: int,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> None:
    schedule = session.get(Schedule, schedule_id)
    if schedule is None:
        raise HTTPException(status_code=404, detail="Schedule not found")
    if user.role != ROLE_EMPLOYER and schedule.employee_id != user.id:
        raise HTTPException(status_code=403, detail="Not your schedule")
    session.delete(schedule)
    session.commit()
