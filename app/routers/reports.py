from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from ..database import get_session
from ..deps import require_role
from ..models import ROLE_EMPLOYEE, ROLE_EMPLOYER, Checkin, Schedule, User
from ..schemas import DailyPoint, EmployeeSummary, ReportSummary
from ..services import minutes_between

router = APIRouter(prefix="/reports", tags=["reports"])

ALLOWED_RANGES = (7, 30, 90)


@router.get("/summary", response_model=ReportSummary)
def summary(
    days: int = 7,
    session: Session = Depends(get_session),
    _: User = Depends(require_role(ROLE_EMPLOYER)),
) -> ReportSummary:
    if days not in ALLOWED_RANGES:
        days = 7
    since = datetime.utcnow() - timedelta(days=days)

    employees = session.exec(
        select(User).where(User.role == ROLE_EMPLOYEE)
    ).all()
    schedules = session.exec(
        select(Schedule).where(Schedule.start >= since)
    ).all()
    checkins = session.exec(
        select(Checkin).where(Checkin.check_in >= since)
    ).all()

    per_employee: list[EmployeeSummary] = []
    for emp in employees:
        emp_schedules = [s for s in schedules if s.employee_id == emp.id]
        emp_checkins = [c for c in checkins if c.employee_id == emp.id]
        scheduled = sum(minutes_between(s.start, s.end) for s in emp_schedules)
        worked = sum(
            minutes_between(c.check_in, c.check_out)
            for c in emp_checkins
            if c.check_out is not None
        )
        per_employee.append(
            EmployeeSummary(
                employee_id=emp.id,
                name=emp.name,
                scheduled_minutes=scheduled,
                checkin_count=len(emp_checkins),
                worked_minutes=worked,
            )
        )

    daily: dict[str, DailyPoint] = {}

    def _bucket(day: str) -> DailyPoint:
        if day not in daily:
            daily[day] = DailyPoint(date=day, checkins=0, scheduled_minutes=0)
        return daily[day]

    for c in checkins:
        _bucket(c.check_in.date().isoformat()).checkins += 1
    for s in schedules:
        _bucket(s.start.date().isoformat()).scheduled_minutes += minutes_between(
            s.start, s.end
        )

    daily_sorted = [daily[k] for k in sorted(daily.keys())]
    return ReportSummary(range_days=days, employees=per_employee, daily=daily_sorted)
