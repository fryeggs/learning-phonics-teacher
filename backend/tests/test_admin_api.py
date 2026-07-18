import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.auth_security import login_limiter, recovery_limiter
from app.models.database import Base, get_db
from app.models.phonics import (
    PhonicsCertificationEvidence,
    PhonicsDailyActivity,
    PhonicsIntroductionProgress,
    PhonicsProgress,
    PhonicsPronunciationAttempt,
    PhonicsSkillEvidence,
    PhonicsStudySession,
)
from app.models.user import User
from app.routes.auth import get_current_user_dependency
from app.schemas.user import UserResponse
from app.services.user_service import UserService


def make_admin_client():
    login_limiter.clear_all()
    recovery_limiter.clear_all()
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    testing_session = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    with testing_session() as db:
        admin = User(
            username="owner",
            email="owner@example.com",
            password_hash=UserService.hash_password("owner-password"),
            full_name="系统管理员",
            is_admin=True,
        )
        learner = User(
            username="learner",
            email="learner@example.com",
            password_hash=UserService.hash_password("learner-password"),
            full_name="学习者",
        )
        db.add_all([admin, learner])
        db.commit()
        db.refresh(admin)
        db.refresh(learner)
        admin_id = admin.id
        learner_id = learner.id

    def override_db():
        with testing_session() as db:
            yield db

    async def override_admin():
        with testing_session() as db:
            return UserResponse.model_validate(db.get(User, admin_id))

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_current_user_dependency] = override_admin
    return TestClient(app), testing_session, admin_id, learner_id


def test_admin_can_search_paginated_users():
    client, _, _, _ = make_admin_client()

    response = client.get("/api/admin/users", params={"q": "learner", "page": 1, "page_size": 20})

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert [user["username"] for user in response.json()["items"]] == ["learner"]


def test_non_admin_cannot_list_users():
    client, testing_session, _, learner_id = make_admin_client()

    async def override_learner():
        with testing_session() as db:
            return UserResponse.model_validate(db.get(User, learner_id))

    app.dependency_overrides[get_current_user_dependency] = override_learner
    response = client.get("/api/admin/users")

    assert response.status_code == 403


def test_admin_can_disable_promote_and_reset_another_user():
    client, testing_session, _, learner_id = make_admin_client()

    disabled = client.patch(
        f"/api/admin/users/{learner_id}/status",
        json={"is_active": False},
    )
    promoted = client.patch(
        f"/api/admin/users/{learner_id}/role",
        json={"is_admin": True},
    )
    reset = client.post(
        f"/api/admin/users/{learner_id}/reset-password",
        json={"new_password": "temporary-password"},
    )

    assert disabled.status_code == 200
    assert disabled.json()["is_active"] is False
    assert promoted.status_code == 200
    assert promoted.json()["is_admin"] is True
    assert reset.status_code == 200
    with testing_session() as db:
        learner = db.get(User, learner_id)
        assert UserService.verify_password("temporary-password", learner.password_hash)


def test_admin_can_see_and_resolve_password_recovery_requests():
    client, testing_session, _, learner_id = make_admin_client()
    with testing_session() as db:
        request, _, _ = UserService(db).create_password_reset_request("learner")
        assert request is not None

    pending = client.get("/api/admin/password-reset-requests")
    reset = client.post(
        f"/api/admin/users/{learner_id}/reset-password",
        json={"new_password": "temporary-password"},
    )
    resolved = client.get("/api/admin/password-reset-requests")

    assert pending.status_code == 200
    assert [item["username"] for item in pending.json()] == ["learner"]
    assert reset.status_code == 200
    assert resolved.json() == []


def test_admin_cannot_remove_own_access_or_reset_own_password():
    client, _, admin_id, _ = make_admin_client()

    disable = client.patch(
        f"/api/admin/users/{admin_id}/status",
        json={"is_active": False},
    )
    demote = client.patch(
        f"/api/admin/users/{admin_id}/role",
        json={"is_admin": False},
    )
    reset = client.post(
        f"/api/admin/users/{admin_id}/reset-password",
        json={"new_password": "temporary-password"},
    )

    assert disable.status_code == 400
    assert demote.status_code == 400
    assert reset.status_code == 400


def test_inactive_user_cannot_log_in():
    client, testing_session, _, learner_id = make_admin_client()
    with testing_session() as db:
        learner = db.get(User, learner_id)
        learner.is_active = False
        db.commit()

    response = client.post(
        "/api/auth/login",
        json={"username": "learner", "password": "learner-password"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "账号或密码错误"


def test_inactive_user_existing_token_is_rejected():
    client, testing_session, _, learner_id = make_admin_client()
    app.dependency_overrides.pop(get_current_user_dependency, None)
    with testing_session() as db:
        learner = db.get(User, learner_id)
        learner.is_active = False
        token, refresh_token = UserService(db).create_session(learner)
        db.commit()

    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "登录状态已失效，请重新登录"

    client.cookies.set("learning_refresh_token", refresh_token, path="/api/auth")
    refresh = client.post("/api/auth/refresh")
    assert refresh.status_code == 401
    assert refresh.json()["detail"] == "刷新登录状态失败，请重新登录"


def test_admin_can_permanently_delete_user_and_all_owned_rows():
    client, testing_session, _, learner_id = make_admin_client()
    owned_models = (
        PhonicsProgress,
        PhonicsSkillEvidence,
        PhonicsCertificationEvidence,
        PhonicsDailyActivity,
        PhonicsIntroductionProgress,
        PhonicsStudySession,
        PhonicsPronunciationAttempt,
    )
    with testing_session() as db:
        db.execute(PhonicsProgress.__table__.insert().values(user_id=learner_id, rule_id=999))
        db.execute(
            PhonicsSkillEvidence.__table__.insert().values(
                user_id=learner_id,
                rule_id=999,
                skill_mode="decoding",
            )
        )
        db.execute(
            PhonicsCertificationEvidence.__table__.insert().values(
                user_id=learner_id,
                rule_id=999,
                skill_mode="decoding",
            )
        )
        db.execute(PhonicsDailyActivity.__table__.insert().values(user_id=learner_id))
        db.execute(
            PhonicsIntroductionProgress.__table__.insert().values(
                user_id=learner_id,
                rule_id=999,
            )
        )
        db.execute(
            PhonicsStudySession.__table__.insert().values(
                session_id="delete-user-session",
                user_id=learner_id,
                session_type="daily",
                items_json="[]",
            )
        )
        db.execute(
            PhonicsPronunciationAttempt.__table__.insert().values(
                user_id=learner_id,
                target_word="pat",
            )
        )
        db.commit()

    response = client.delete(f"/api/admin/users/{learner_id}")

    assert response.status_code == 200
    assert response.json() == {"message": "账号已永久删除"}
    with testing_session() as db:
        assert db.get(User, learner_id) is None
        for model in owned_models:
            assert db.query(model).filter(model.user_id == learner_id).count() == 0


def test_non_admin_cannot_delete_user():
    client, testing_session, admin_id, learner_id = make_admin_client()

    async def override_learner():
        with testing_session() as db:
            return UserResponse.model_validate(db.get(User, learner_id))

    app.dependency_overrides[get_current_user_dependency] = override_learner

    response = client.delete(f"/api/admin/users/{admin_id}")

    assert response.status_code == 403


def test_admin_cannot_delete_own_account():
    client, _, admin_id, _ = make_admin_client()

    response = client.delete(f"/api/admin/users/{admin_id}")

    assert response.status_code == 400
    assert response.json()["detail"] == "不能删除当前登录的管理员账号"


def test_admin_delete_returns_not_found_for_unknown_user():
    client, _, _, _ = make_admin_client()

    response = client.delete("/api/admin/users/999999")

    assert response.status_code == 404
    assert response.json()["detail"] == "用户不存在"


def test_deleted_account_tokens_cannot_authenticate_reused_user_id():
    client, testing_session, _, learner_id = make_admin_client()
    with testing_session() as db:
        learner = db.get(User, learner_id)
        access_token, refresh_token = UserService(db).create_session(learner)

    deleted = client.delete(f"/api/admin/users/{learner_id}")
    assert deleted.status_code == 200

    with testing_session() as db:
        replacement = User(
            username="replacement-admin",
            email="replacement@example.com",
            password_hash=UserService.hash_password("replacement-password"),
            is_admin=True,
        )
        db.add(replacement)
        db.commit()
        db.refresh(replacement)
        assert replacement.id == learner_id

    current_user = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    client.cookies.set("learning_refresh_token", refresh_token, path="/api/auth")
    refreshed = client.post("/api/auth/refresh")

    assert current_user.status_code == 401
    assert current_user.json()["detail"] == "登录状态已失效，请重新登录"
    assert refreshed.status_code == 401
    assert refreshed.json()["detail"] == "刷新登录状态失败，请重新登录"
