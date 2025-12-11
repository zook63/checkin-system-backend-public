def test_check_in_and_out(client, employee_headers):
    res = client.post("/checkins/check-in", json={}, headers=employee_headers)
    assert res.status_code == 201
    assert res.json()["check_out"] is None

    out = client.post("/checkins/check-out", json={}, headers=employee_headers)
    assert out.status_code == 200
    assert out.json()["check_out"] is not None


def test_double_check_in_rejected(client, employee_headers):
    client.post("/checkins/check-in", json={}, headers=employee_headers)
    second = client.post("/checkins/check-in", json={}, headers=employee_headers)
    assert second.status_code == 409


def test_check_out_without_open_rejected(client, employee_headers):
    res = client.post("/checkins/check-out", json={}, headers=employee_headers)
    assert res.status_code == 409


def test_open_checkin_endpoint(client, employee_headers):
    assert client.get("/checkins/open", headers=employee_headers).json() is None
    client.post("/checkins/check-in", json={}, headers=employee_headers)
    open_now = client.get("/checkins/open", headers=employee_headers).json()
    assert open_now is not None and open_now["check_out"] is None


def test_employee_cannot_check_in_for_another(client, employee_headers, employer):
    res = client.post(
        "/checkins/check-in",
        json={"employee_id": employer.id},
        headers=employee_headers,
    )
    assert res.status_code == 403


def test_employer_can_check_in_for_employee(client, employer_headers, employee):
    res = client.post(
        "/checkins/check-in",
        json={"employee_id": employee.id},
        headers=employer_headers,
    )
    assert res.status_code == 201
    assert res.json()["employee_id"] == employee.id


def test_check_in_requires_auth(client):
    assert client.post("/checkins/check-in", json={}).status_code == 401
