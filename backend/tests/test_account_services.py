from datetime import timedelta

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.models.auth import AuthAuditEvent, AuthSession, PasswordResetRequest
from backend.app.models.database import Base
from backend.app.models.phonics import PhonicsProgress
from backend.app.models.user import User
from backend.app.schemas.user import UserUpdate
from backend.app.services.auth_runtime import AuthSessionService, PasswordSecurity, utc_now
from backend.app.services.password_recovery import PasswordRecoveryService
from backend.app.services.user_administration import UserAdministrationService
from backend.app.services.user_repository import UserRepository


TEST_PASSWORD_HASH = PasswordSecurity.hash_password("fixture password 2026")


def make_session():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    return sessionmaker(autocommit=False, autoflush=False, bind=engine)()


def add_user(db, username: str, email: str) -> User:
    user = User(
        username=username,
        email=email,
        password_hash=TEST_PASSWORD_HASH,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def test_user_repository_keeps_identifier_and_exclusion_queries_consistent():
    db = make_session()
    try:
        first = add_user(db, "first", "First@Example.com")
        second = add_user(db, "second", "second@example.com")
        users = UserRepository(db)

        assert users.get_by_identifier("  first  ").id == first.id
        assert users.get_by_identifier("FIRST@example.COM").id == first.id
        assert users.get_by_username("second").id == second.id
        assert users.get_by_username("second", exclude_user_id=second.id) is None
        assert users.get_by_email("SECOND@EXAMPLE.COM", exclude_user_id=second.id) is None
    finally:
        db.close()


def test_password_recovery_owns_request_expiry_one_time_use_and_session_revocation():
    db = make_session()
    try:
        user = add_user(db, "learner", "learner@example.com")
        users = UserRepository(db)
        auth_sessions = AuthSessionService(db)
        recovery = PasswordRecoveryService(
            db,
            users=users,
            auth_sessions=auth_sessions,
        )
        auth_sessions.create_session(user)

        unknown = recovery.create_password_reset_request("missing")
        first_request, _, first_token = recovery.create_password_reset_request("learner")
        second_request, _, second_token = recovery.create_password_reset_request("learner")

        assert unknown == (None, None, "")
        assert first_request.status == "expired"
        assert second_request.status == "pending"
        assert first_token != second_token
        assert first_request.token_hash != first_token
        assert second_request.token_hash != second_token

        assert recovery.reset_password_with_token(
            second_token,
            "replacement password 2026",
        ) is True
        assert recovery.reset_password_with_token(
            second_token,
            "another replacement 2026",
        ) is False

        db.refresh(user)
        db.refresh(second_request)
        assert PasswordSecurity.verify_password(
            "replacement password 2026",
            user.password_hash,
        )
        assert second_request.status == "used"
        assert db.query(AuthSession).one().revoked_at is not None
        assert db.query(AuthAuditEvent).filter_by(
            event_type="password_reset_completed",
            success=True,
        ).count() == 1
        assert db.query(AuthAuditEvent).filter_by(
            event_type="password_reset_requested",
            success=False,
        ).count() == 1
    finally:
        db.close()


def test_administration_service_reuses_identity_recovery_and_session_boundaries():
    db = make_session()
    try:
        first = add_user(db, "first", "first@example.com")
        second = add_user(db, "second", "second@example.com")
        users = UserRepository(db)
        auth_sessions = AuthSessionService(db)
        recovery = PasswordRecoveryService(
            db,
            users=users,
            auth_sessions=auth_sessions,
        )
        administration = UserAdministrationService(
            db,
            users=users,
            auth_sessions=auth_sessions,
            password_recovery=recovery,
        )

        with pytest.raises(ValueError, match="用户名已存在"):
            administration.update_user(first.id, UserUpdate(username=second.username))

        updated = administration.update_user(
            first.id,
            UserUpdate(full_name="更新后的学习者", email="FIRST.NEW@example.com"),
        )
        assert updated.full_name == "更新后的学习者"
        assert updated.email == "FIRST.NEW@example.com"

        recovery.create_password_reset_request(first.username)
        auth_sessions.create_session(first)
        reset_user = administration.reset_password(
            first.id,
            "administrator reset 2026",
        )
        assert PasswordSecurity.verify_password(
            "administrator reset 2026",
            reset_user.password_hash,
        )
        assert db.query(PasswordResetRequest).filter_by(status="resolved").count() == 1
        assert db.query(AuthSession).filter_by(user_id=first.id).one().revoked_at is not None
    finally:
        db.close()


def test_administration_service_owns_paging_recovery_queries_and_disable_side_effects(
    monkeypatch,
):
    db = make_session()
    try:
        first = add_user(db, "first", "first@example.com")
        second = add_user(db, "second", "second@example.com")
        third = add_user(db, "third", "third@example.com")
        recovery = PasswordRecoveryService(db)
        recovery.create_password_reset_request(second.username)
        session_service = AuthSessionService(db)
        session_service.create_session(second)
        administration = UserAdministrationService(db)

        users, total = administration.list_users(page=2, page_size=2)
        matching, matching_total = administration.list_users(search="THIRD")
        requests = administration.list_password_reset_requests()

        assert [user.id for user in users] == [third.id]
        assert total == 3
        assert [user.id for user in matching] == [third.id]
        assert matching_total == 1
        assert [(request.user_id, user.id) for request, user in requests] == [
            (second.id, second.id)
        ]

        original_commit = db.commit
        commit_count = 0

        def counted_commit():
            nonlocal commit_count
            commit_count += 1
            original_commit()

        monkeypatch.setattr(db, "commit", counted_commit)
        disabled = administration.update_user(
            second.id,
            UserUpdate(is_active=False),
        )

        assert disabled.is_active is False
        assert commit_count == 2
        assert db.query(AuthSession).filter_by(user_id=second.id).one().revoked_at is not None
        assert db.query(AuthAuditEvent).filter_by(
            user_id=second.id,
            event_type="sessions_revoked",
            detail="account_disabled",
        ).count() == 1
        assert first.is_active is True
    finally:
        db.close()


def test_shared_password_change_stage_remains_inside_the_outer_transaction():
    db = make_session()
    try:
        user = add_user(db, "staged", "staged@example.com")
        users = UserRepository(db)
        auth_sessions = AuthSessionService(db)
        recovery = PasswordRecoveryService(
            db,
            users=users,
            auth_sessions=auth_sessions,
        )
        reset_request, _, _ = recovery.create_password_reset_request(user.username)
        auth_sessions.create_session(user)
        original_hash = user.password_hash

        recovery.stage_password_change(
            user,
            "outer transaction password 2026",
            event_type="password_changed",
            detail="transaction_test",
        )
        db.flush()
        assert user.password_hash != original_hash
        assert db.query(PasswordResetRequest).filter_by(status="resolved").count() == 1
        assert db.query(AuthSession).one().revoked_at is not None
        assert db.query(AuthAuditEvent).filter_by(detail="transaction_test").count() == 1

        db.rollback()
        db.refresh(user)
        db.refresh(reset_request)
        assert user.password_hash == original_hash
        assert reset_request.status == "pending"
        assert db.query(AuthSession).one().revoked_at is None
        assert db.query(AuthAuditEvent).filter_by(detail="transaction_test").count() == 0
    finally:
        db.close()


def test_administration_delete_rolls_back_all_prior_cascade_steps(monkeypatch):
    db = make_session()
    try:
        user = add_user(db, "rollback", "rollback@example.com")
        db.add(PhonicsProgress(user_id=user.id, rule_id=999))
        db.add(
            PasswordResetRequest(
                user_id=user.id,
                token_hash="rollback-token-hash",
                status="pending",
                expires_at=utc_now() + timedelta(minutes=20),
            )
        )
        db.commit()
        AuthSessionService(db).create_session(user)

        administration = UserAdministrationService(db)

        def fail_before_parent_delete(_user):
            raise RuntimeError("injected parent delete failure")

        monkeypatch.setattr(db, "delete", fail_before_parent_delete)
        with pytest.raises(RuntimeError, match="injected parent delete failure"):
            administration.delete_user(user.id)

        assert db.get(User, user.id) is not None
        assert db.query(PhonicsProgress).filter_by(user_id=user.id).count() == 1
        assert db.query(PasswordResetRequest).filter_by(user_id=user.id).count() == 1
        assert db.query(AuthSession).filter_by(user_id=user.id).count() == 1
    finally:
        db.close()
