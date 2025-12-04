def _schedule(employee_id, start, end, title="Therapy"):
    return {
        "employee_id": employee_id,
        "title": title,
        "patient": "Pat",
        "notes": "",
        "start": start,
        "end": end,
    }


def test_create_schedule(client, employer_headers, employee):
    res = client.post(
        "/schedules",
        json=_schedule(employee.id, "2026-03-02T09:00:00", "2026-03-02T10:00:00"),
        headers=employer_headers,
    )
    assert res.status_code == 201
    assert res.json()["title"] == "Therapy"


def test_end_before_start_rejected(client, employer_headers, employee):
    res = client.post(
        "/schedules",
        json=_schedule(employee.id, "2026-03-02T11:00:00", "2026-03-02T10:00:00"),
        headers=employer_headers,
    )
    assert res.status_code == 422


def test_overlapping_schedule_conflict(client, employer_headers, employee):
    first = client.post(
        "/schedules",
        json=_schedule(employee.id, "2026-03-02T09:00:00", "2026-03-02T10:00:00"),
        headers=employer_headers,
    )
    assert first.status_code == 201
    # Overlaps the 09:00–10:00 slot.
    second = client.post(
        "/schedules",
        json=_schedule(employee.id, "2026-03-02T09:30:00", "2026-03-02T10:30:00"),
        headers=employer_headers,
    )
    assert second.status_code == 409


def test_adjacent_schedule_allowed(client, employer_headers, employee):
    client.post(
        "/schedules",
        json=_schedule(employee.id, "2026-03-02T09:00:00", "2026-03-02T10:00:00"),
        headers=employer_headers,
    )
    # Starts exactly when the previous ends — half-open ranges do not overlap.
    res = client.post(
        "/schedules",
        json=_schedule(employee.id, "2026-03-02T10:00:00", "2026-03-02T11:00:00"),
        headers=employer_headers,
    )
    assert res.status_code == 201


def test_employee_cannot_schedule_for_others(client, employee_headers, employee, employer):
    res = client.post(
        "/schedules",
        json=_schedule(employer.id, "2026-03-02T09:00:00", "2026-03-02T10:00:00"),
        headers=employee_headers,
    )
    assert res.status_code == 403


def test_update_then_delete_schedule(client, employer_headers, employee):
    created = client.post(
        "/schedules",
        json=_schedule(employee.id, "2026-03-02T09:00:00", "2026-03-02T10:00:00"),
        headers=employer_headers,
    ).json()
    upd = client.patch(
        f"/schedules/{created['id']}",
        json={"title": "Assessment"},
        headers=employer_headers,
    )
    assert upd.status_code == 200
    assert upd.json()["title"] == "Assessment"

    dele = client.delete(f"/schedules/{created['id']}", headers=employer_headers)
    assert dele.status_code == 204


def test_employee_only_sees_own_schedules(client, employer_headers, employee_headers, employee, employer):
    client.post(
        "/schedules",
        json=_schedule(employee.id, "2026-03-02T09:00:00", "2026-03-02T10:00:00"),
        headers=employer_headers,
    )
    client.post(
        "/schedules",
        json=_schedule(employer.id, "2026-03-02T09:00:00", "2026-03-02T10:00:00"),
        headers=employer_headers,
    )
    mine = client.get("/schedules", headers=employee_headers).json()
    assert len(mine) == 1
    assert mine[0]["employee_id"] == employee.id
