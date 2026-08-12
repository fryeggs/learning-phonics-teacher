import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.auth_security import login_limiter, recovery_limiter
from app.main import app
from app.models.auth import AuthSession, PasswordResetRequest
from app.models.database import Base, get_db
from app.models.user import User
from app.services.user_service import UserService
from app.services.email_service import password_reset_email_configured


def make_auth_client():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    testing_session = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    with testing_session() as db:
        user = User(
            username="learner",
            email="learner@example.com",
            password_hash=UserService.hash_password("correct horse 2026"),
            full_name="学习者",
            age=9,
            is_active=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        user_id = user.id

    def override_db():
        with testing_session() as db:
            yield db

    app.dependency_overrides.clear()
    app.dependency_overrides[get_db] = override_db
    login_limiter.clear_all()
    recovery_limiter.clear_all()
    return TestClient(app), testing_session, user_id


def login(client: TestClient):
    return client.post(
        "/api/auth/login",
        json={"username": "learner", "password": "correct horse 2026"},
    )


def test_login_uses_uniform_errors_and_an_http_only_refresh_cookie():
    client, _, _ = make_auth_client()

    unknown = client.post(
        "/api/auth/login",
        json={"username": "missing", "password": "wrong password"},
    )
    wrong = client.post(
        "/api/auth/login",
        json={"username": "learner", "password": "wrong password"},
    )
    success = login(client)

    assert unknown.status_code == wrong.status_code == 401
    assert unknown.json()["detail"] == wrong.json()["detail"] == "账号或密码错误"
    assert success.status_code == 200
    assert success.json()["expires_in"] == 15 * 60
    assert "refresh_token" not in success.json()
    cookie = success.headers["set-cookie"]
    assert "learning_refresh_token=" in cookie
    assert "HttpOnly" in cookie
    assert "SameSite=lax" in cookie


def test_refresh_rotates_once_and_reuse_revokes_the_session():
    client, testing_session, _ = make_auth_client()
    response = login(client)
    old_refresh = response.cookies.get("learning_refresh_token")

    rotated = client.post("/api/auth/refresh")
    new_refresh = rotated.cookies.get("learning_refresh_token")
    assert rotated.status_code == 200
    assert new_refresh and new_refresh != old_refresh

    client.cookies.set("learning_refresh_token", old_refresh, path="/api/auth")
    reused = client.post("/api/auth/refresh")
    assert reused.status_code == 401
    with testing_session() as db:
        assert db.query(AuthSession).filter(AuthSession.revoked_at.is_not(None)).count() == 1


def test_logout_revokes_the_access_token_immediately():
    client, _, _ = make_auth_client()
    response = login(client)
    access_token = response.json()["access_token"]

    before = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    logged_out = client.post("/api/auth/logout")
    after = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )

    assert before.status_code == 200
    assert logged_out.status_code == 200
    assert after.status_code == 401


def test_forgot_password_is_generic_and_supports_admin_assistance(monkeypatch):
    client, testing_session, user_id = make_auth_client()
    monkeypatch.delenv("SMTP_HOST", raising=False)
    monkeypatch.delenv("FROM_EMAIL", raising=False)
    monkeypatch.delenv("PUBLIC_APP_URL", raising=False)

    known = client.post("/api/auth/forgot-password", json={"identifier": "learner"})
    unknown = client.post("/api/auth/forgot-password", json={"identifier": "missing"})

    assert known.status_code == unknown.status_code == 200
    assert known.json() == unknown.json()
    with testing_session() as db:
        request = db.query(PasswordResetRequest).filter_by(user_id=user_id).one()
        assert request.status == "pending"
        assert len(request.token_hash) == 64


def test_email_recovery_requires_an_explicit_operator_enable_flag(monkeypatch):
    monkeypatch.setenv("SMTP_HOST", "smtp.example.test")
    monkeypatch.setenv("FROM_EMAIL", "sender@example.test")
    monkeypatch.setenv("PUBLIC_APP_URL", "https://learning.example.test")
    monkeypatch.delenv("ENABLE_PASSWORD_RESET_EMAIL", raising=False)
    assert password_reset_email_configured() is False

    monkeypatch.setenv("ENABLE_PASSWORD_RESET_EMAIL", "true")
    assert password_reset_email_configured() is True


def test_one_time_reset_revokes_existing_sessions_and_cannot_be_reused():
    client, testing_session, user_id = make_auth_client()
    logged_in = login(client)
    old_access = logged_in.json()["access_token"]
    with testing_session() as db:
        reset_request, _, raw_token = UserService(db).create_password_reset_request("learner")
        assert reset_request is not None

    reset = client.post(
        "/api/auth/reset-password",
        json={"token": raw_token, "new_password": "new secure phrase 2026"},
    )
    reused = client.post(
        "/api/auth/reset-password",
        json={"token": raw_token, "new_password": "another secure phrase 2026"},
    )
    old_session = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {old_access}"},
    )

    assert reset.status_code == 200
    assert reused.status_code == 400
    assert old_session.status_code == 401
    with testing_session() as db:
        user = db.get(User, user_id)
        assert UserService.verify_password("new secure phrase 2026", user.password_hash)


def test_login_failure_rate_limit_returns_retry_after():
    client, _, _ = make_auth_client()
    for _ in range(5):
        response = client.post(
            "/api/auth/login",
            json={"username": "learner", "password": "wrong password"},
        )
        assert response.status_code == 401

    limited = client.post(
        "/api/auth/login",
        json={"username": "learner", "password": "wrong password"},
    )
    assert limited.status_code == 429
    assert int(limited.headers["retry-after"]) > 0


def test_refresh_contract_uses_cookie_instead_of_query_or_json_body():
    operation = app.openapi()["paths"]["/api/auth/refresh"]["post"]
    cookie_parameters = [
        parameter
        for parameter in operation.get("parameters", [])
        if parameter.get("in") == "cookie"
    ]
    assert [parameter["name"] for parameter in cookie_parameters] == ["learning_refresh_token"]
    assert "requestBody" not in operation


def test_auth_session_accepts_postgresql_timezone_aware_expiry():
    client, testing_session, _ = make_auth_client()
    response = login(client)
    token_data = UserService.verify_token(response.json()["access_token"])

    with testing_session() as db:
        session = db.query(AuthSession).one()
        session.expires_at = datetime.now(timezone.utc) + timedelta(days=1)

        assert UserService(db).validate_token_session(token_data) is not None


def test_password_reset_accepts_postgresql_timezone_aware_expiry():
    _, testing_session, _ = make_auth_client()

    with testing_session() as db:
        reset_request, _, raw_token = UserService(db).create_password_reset_request("learner")
        reset_request.expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)

        assert UserService(db).reset_password_with_token(
            raw_token,
            "another secure phrase 2026",
        ) is True
