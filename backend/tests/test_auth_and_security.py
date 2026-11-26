from tests.conftest import register_and_get_headers


def test_register_login_logout_and_revocation(test_client):
    # Register
    reg = test_client.post(
        "/api/auth/register",
        json={"name": "Bob Analyst", "email": "bob@example.com", "password": "SecurePassword!9"},
    )
    assert reg.status_code == 201
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Profile access works
    me = test_client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == "bob@example.com"

    # Logout revokes session server-side
    out = test_client.post("/api/auth/logout", headers=headers)
    assert out.status_code == 200

    # Revoked token must fail
    me_after = test_client.get("/api/auth/me", headers=headers)
    assert me_after.status_code == 401

    # Login issues fresh token
    login = test_client.post(
        "/api/auth/login",
        json={"email": "bob@example.com", "password": "SecurePassword!9"},
    )
    assert login.status_code == 200
    assert login.json()["user"]["email"] == "bob@example.com"


def test_user_data_isolation_and_ssrf_blocking(test_client):
    headers_alice = register_and_get_headers(test_client, "alice@example.com")
    headers_charlie = register_and_get_headers(test_client, "charlie@example.com")

    # Alice creates a private investigation
    created = test_client.post(
        "/api/investigations/analyze",
        headers=headers_alice,
        json={
            "input_type": "text",
            "content": "My private portfolio claim: Bitcoin is tax-free in India.",
        },
    )
    assert created.status_code == 201
    inv_id = created.json()["id"]

    # Charlie cannot access or delete Alice's private investigation
    forbidden_get = test_client.get(f"/api/investigations/{inv_id}", headers=headers_charlie)
    assert forbidden_get.status_code == 403

    forbidden_del = test_client.delete(f"/api/investigations/{inv_id}", headers=headers_charlie)
    assert forbidden_del.status_code == 403

    # Charlie's list must be empty
    charlie_list = test_client.get("/api/investigations", headers=headers_charlie)
    assert charlie_list.status_code == 200
    assert charlie_list.json() == []

    # SSRF protection blocks localhost & private IP URLs
    ssrf_resp = test_client.post(
        "/api/investigations/analyze",
        headers=headers_alice,
        json={"input_type": "url", "content": "http://127.0.0.1:8000/api/system/health"},
    )
    assert ssrf_resp.status_code == 400
    assert "blocked" in ssrf_resp.json()["detail"].lower()


def test_change_password_and_account_stats(test_client):
    headers = register_and_get_headers(test_client, "pwuser@example.com", "OldPass123!")

    stats = test_client.get("/api/auth/stats", headers=headers)
    assert stats.status_code == 200
    assert stats.json()["active_sessions"] >= 1

    bad_pw = test_client.post(
        "/api/auth/change-password",
        headers=headers,
        json={"current_password": "WrongPassword", "new_password": "NewStrongPass99!"},
    )
    assert bad_pw.status_code == 400

    ok_pw = test_client.post(
        "/api/auth/change-password",
        headers=headers,
        json={"current_password": "OldPass123!", "new_password": "NewStrongPass99!"},
    )
    assert ok_pw.status_code == 200

    new_login = test_client.post(
        "/api/auth/login",
        json={"email": "pwuser@example.com", "password": "NewStrongPass99!"},
    )
    assert new_login.status_code == 200

    ev = test_client.get("/api/evidence/sources")
    assert ev.status_code == 200
    assert ev.json()["total_sources"] == 18
