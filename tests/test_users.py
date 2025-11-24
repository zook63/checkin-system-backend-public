def _new_user_payload(**overrides):
    payload = {
        "name": "Dana Lee",
        "username": "dana",
        "password": "password",
        "role": "employee",
        "department": "Therapy",
        "title": "Therapist",
    }
    payload.update(overrides)
    return payload


def test_employer_can_create_user(client, employer_headers):
    res = client.post("/users", json=_new_user_payload(), headers=employer_headers)
    assert res.status_code == 201
    body = res.json()
    assert body["username"] == "dana"
    assert body["id"] > 0
    assert "password" not in body and "password_hash" not in body


def test_username_is_normalized(client, employer_headers):
    res = client.post(
        "/users", json=_new_user_payload(username="  DANA  "), headers=employer_headers
    )
    assert res.status_code == 201
    assert res.json()["username"] == "dana"


def test_employee_cannot_create_user(client, employee_headers):
    res = client.post("/users", json=_new_user_payload(), headers=employee_headers)
    assert res.status_code == 403


def test_duplicate_username_rejected(client, employer_headers, employee):
    # `employee` fixture already created username "anna".
    res = client.post(
        "/users", json=_new_user_payload(username="anna"), headers=employer_headers
    )
    assert res.status_code == 409


def test_invalid_role_rejected(client, employer_headers):
    res = client.post(
        "/users", json=_new_user_payload(role="superadmin"), headers=employer_headers
    )
    assert res.status_code == 422


def test_list_users_requires_auth(client):
    assert client.get("/users").status_code == 401


def test_update_and_delete_user(client, employer_headers, employee):
    upd = client.patch(
        f"/users/{employee.id}", json={"title": "Lead"}, headers=employer_headers
    )
    assert upd.status_code == 200
    assert upd.json()["title"] == "Lead"

    dele = client.delete(f"/users/{employee.id}", headers=employer_headers)
    assert dele.status_code == 204
    assert client.get(f"/users/{employee.id}", headers=employer_headers).status_code == 404
