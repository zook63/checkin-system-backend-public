def test_login_success(client, employee):
    res = client.post("/auth/login", json={"username": "anna", "password": "password"})
    assert res.status_code == 200
    body = res.json()
    assert body["access_token"]
    assert body["refresh_token"]
    assert body["token_type"] == "bearer"


def test_login_is_case_insensitive_on_username(client, employee):
    res = client.post("/auth/login", json={"username": "ANNA", "password": "password"})
    assert res.status_code == 200


def test_login_wrong_password(client, employee):
    res = client.post("/auth/login", json={"username": "anna", "password": "nope"})
    assert res.status_code == 401


def test_login_unknown_user(client):
    res = client.post("/auth/login", json={"username": "ghost", "password": "x"})
    assert res.status_code == 401


def test_me_returns_current_user(client, employee_headers):
    res = client.get("/auth/me", headers=employee_headers)
    assert res.status_code == 200
    assert res.json()["username"] == "anna"
    assert "password_hash" not in res.json()


def test_me_requires_auth(client):
    assert client.get("/auth/me").status_code == 401


def test_refresh_returns_new_tokens(client, employee):
    login = client.post(
        "/auth/login", json={"username": "anna", "password": "password"}
    ).json()
    res = client.post("/auth/refresh", json={"refresh_token": login["refresh_token"]})
    assert res.status_code == 200
    assert res.json()["access_token"]


def test_refresh_rejects_access_token(client, employee):
    login = client.post(
        "/auth/login", json={"username": "anna", "password": "password"}
    ).json()
    # Passing an access token where a refresh token is expected must fail.
    res = client.post("/auth/refresh", json={"refresh_token": login["access_token"]})
    assert res.status_code == 401
