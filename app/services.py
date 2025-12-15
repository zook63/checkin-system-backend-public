from datetime import datetime, timezone
from typing import Optional

from sqlmodel import Session, select

from .models import Schedule


def to_naive_utc(dt: datetime) -> datetime:
    """Normalize a datetime to naive UTC so all comparisons are consistent."""
    if dt.tzinfo is not None:
        dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


def ranges_overlap(
    a_start: datetime, a_end: datetime, b_start: datetime, b_end: datetime
) -> bool:
    """Half-open overlap: [a_start, a_end) intersects [b_start, b_end)."""
    return a_start < b_end and b_start < a_end


def find_schedule_conflict(
    session: Session,
    employee_id: int,
    start: datetime,
    end: datetime,
    ignore_id: Optional[int] = None,
) -> Optional[Schedule]:
    """Return the first existing schedule that overlaps the given window, if any."""
    existing = session.exec(
        select(Schedule).where(Schedule.employee_id == employee_id)
    ).all()
    for s in existing:
        if ignore_id is not None and s.id == ignore_id:
            continue
        if ranges_overlap(start, end, s.start, s.end):
            return s
    return None


def minutes_between(start: datetime, end: datetime) -> int:
    return max(0, int((end - start).total_seconds() // 60))
