from datetime import timedelta

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.models.auth import AuthAuditEvent, AuthSession, PasswordResetRequest
from backend.app.models.database import Base, ensure_tables
from backend.app.models.user import User
from backend.app.services.auth_runtime import (
    AuthSessionService,
    PasswordSecurity,
    TokenCodec,
)
from backend.app.services.user_service import UserService


def make_session():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    return sessionmaker(autocommit=False, autoflush=False, bind=engine)()


def make_user(db):
    user = User(
        username="runtime-learner",
        email="runtime@example.com",
        password_hash=PasswordSecurity.hash_password("runtime password 2026"),
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def test_password_and_token_primitives_remain_compatible_with_user_facade():
    db = make_session()
    try:
        user = make_user(db)
        assert UserService.verify_password(
            "runtime password 2026",
            user.password_hash,
        )
        assert UserService.password_version(user) == PasswordSecurity.password_version(user)
        previous_version = PasswordSecurity.password_version(user)
        user.password_hash = PasswordSecurity.hash_password("replacement password 2026")
        assert PasswordSecurity.password_version(user) != previous_version

        common = {
            "sub": user.username,
            "user_id": user.id,
            "sid": "runtime-session",
            "pwdv": PasswordSecurity.password_version(user),
        }
        access_token = TokenCodec.create_access_token(common)
        assert UserService.verify_token(access_token) == TokenCodec.verify_token(access_token)
        assert TokenCodec.verify_token(access_token, "refresh") is None

        refresh_token = TokenCodec.create_refresh_token({**common, "jti": "one-time-id"})
        refresh_data = TokenCodec.verify_token(refresh_token, "refresh")
        assert refresh_data is not None
        assert refresh_data["session_id"] == "runtime-session"
        assert refresh_data["jti"] == "one-time-id"

        expiring_token = TokenCodec.create_access_token(
            common,
            expires_delta=timedelta(seconds=30),
        )
        durable_token = TokenCodec.create_access_token(
            common,
            expires_delta=timedelta(minutes=5),
        )
        assert TokenCodec.is_token_expired(expiring_token) is True
        assert TokenCodec.is_token_expired(durable_token) is False
    finally:
        db.close()


def test_session_runtime_creates_valid_revocable_session_and_login_audit():
    db = make_session()
    try:
        user = make_user(db)
        runtime = AuthSessionService(db)

        access_token, refresh_token = runtime.create_session(
            user,
            client_ip_hash="hashed-client",
            user_agent="test-agent",
        )
        access_data = TokenCodec.verify_token(access_token)
        refresh_data = TokenCodec.verify_token(refresh_token, "refresh")

        assert access_data is not None
        assert refresh_data is not None
        assert runtime.validate_token_session(access_data).id == user.id
        assert runtime.validate_token_session(
            refresh_data,
            raw_refresh_token=refresh_token,
        ).id == user.id

        session = db.query(AuthSession).one()
        assert session.user_id == user.id
        assert session.user_agent == "test-agent"
        assert session.client_ip_hash == "hashed-client"
        audit = db.query(AuthAuditEvent).filter_by(event_type="login").one()
        assert audit.success is True
        assert audit.user_id == user.id
    finally:
        db.close()


def test_pending_revocation_and_audit_helpers_do_not_commit_outer_transaction():
    db = make_session()
    try:
        user = make_user(db)
        runtime = AuthSessionService(db)
        runtime.create_session(user)

        runtime.revoke_all_sessions_pending(user.id)
        runtime.add_audit_pending("password_changed", user.id, True)
        db.flush()
        assert db.query(AuthSession).one().revoked_at is not None
        assert db.query(AuthAuditEvent).filter_by(event_type="password_changed").count() == 1

        db.rollback()
        assert db.query(AuthSession).one().revoked_at is None
        assert db.query(AuthAuditEvent).filter_by(event_type="password_changed").count() == 0
    finally:
        db.close()


def test_schema_readiness_adds_auth_tables_to_existing_database(tmp_path):
    """Regression check for upgraded deployments using an old SQLite file."""

    db_path = tmp_path / "legacy-learning.db"
    engine = create_engine(
        f"sqlite:///{db_path}",
        connect_args={"check_same_thread": False},
    )
    with engine.begin() as connection:
        connection.execute(
            text(
                """
                CREATE TABLE users (
                    id INTEGER NOT NULL PRIMARY KEY,
                    username VARCHAR(50) NOT NULL,
                    email VARCHAR(100) NOT NULL,
                    password_hash VARCHAR(255) NOT NULL
                )
                """
            )
        )

    ensure_tables(engine)

    with engine.connect() as connection:
        tables = {
            row[0]
            for row in connection.execute(
                text("SELECT name FROM sqlite_master WHERE type='table'")
            )
        }

    assert AuthSession.__tablename__ in tables
    assert PasswordResetRequest.__tablename__ in tables
    assert AuthAuditEvent.__tablename__ in tables
