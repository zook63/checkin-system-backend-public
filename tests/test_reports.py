def _schedule(employee_id, start, end):
    return {
        "employee_id": employee_id,
        "title": "Therapy",
        "patient": "Pat",
        "notes": "",
        "start": start,
        "end": end,
    }


def test_summary_requires_employer(client, employee_headers):
    assert client.get("/reports/summary", headers=employee_headers).status_code == 403


def test_summary_structure_and_totals(client, employer_headers, employee_headers, employee):
    # One 90-minute scheduled session today (use a near-now time so it is in range).
    from datetime import datetime, timedelta

    start = (datetime.utcnow() - timedelta(hours=2)).replace(microsecond=0)
    end = start + timedelta(minutes=90)
    client.post(
        "/schedules",
        json=_schedule(employee.id, start.isoformat(), end.isoformat()),
        headers=employer_headers,
    )
    # A completed check-in for the employee.
    client.post("/checkins/check-in", json={}, headers=employee_headers)
    client.post("/checkins/check-out", json={}, headers=employee_headers)

    res = client.get("/reports/summary?days=7", headers=employer_headers)
    assert res.status_code == 200
    body = res.json()
    assert body["range_days"] == 7
    assert "employees" in body and "daily" in body

    summary = next(e for e in body["employees"] if e["employee_id"] == employee.id)
    assert summary["scheduled_minutes"] == 90
    assert summary["checkin_count"] == 1


def test_invalid_range_defaults_to_seven(client, employer_headers):
    res = client.get("/reports/summary?days=999", headers=employer_headers)
    assert res.status_code == 200
    assert res.json()["range_days"] == 7
