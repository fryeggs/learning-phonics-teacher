import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.models.database import Base, get_db
from app.models.user import User
from app.routes.auth import get_current_user_dependency
from app.schemas.user import UserResponse
from app.services.user_service import UserService


def make_settings_client():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    testing_session = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    db = testing_session()
    learner = User(
        username="learner",
        email="learner@example.com",
        password_hash=UserService.hash_password("old-password"),
        full_name="旧名字",
        age=9,
    )
    other = User(
        username="other",
        email="other@example.com",
        password_hash=UserService.hash_password("other-password"),
        full_name="其他用户",
        age=12,
    )
    db.add_all([learner, other])
    db.commit()
    db.refresh(learner)
    learner_id = learner.id

    def override_db():
        session = testing_session()
        try:
            yield session
        finally:
            session.close()

    async def override_user():
        session = testing_session()
        try:
            return UserResponse.model_validate(session.get(User, learner_id))
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_current_user_dependency] = override_user
    return TestClient(app), testing_session, learner_id


def test_learner_can_update_safe_profile_fields():
    client, testing_session, learner_id = make_settings_client()

    response = client.put(
        "/api/users/profile",
        json={"full_name": "新名字", "email": "new@example.com", "age": 10},
    )

    assert response.status_code == 200
    assert response.json()["full_name"] == "新名字"
    assert response.json()["email"] == "new@example.com"
    with testing_session() as db:
        learner = db.get(User, learner_id)
        assert learner.age == 10
        assert learner.is_admin is False
        assert learner.current_level == 1


def test_learner_cannot_update_privileged_fields():
    client, testing_session, learner_id = make_settings_client()

    response = client.put(
        "/api/users/profile",
        json={"full_name": "普通学习者", "is_admin": True, "current_level": 3},
    )

    assert response.status_code == 422
    with testing_session() as db:
        learner = db.get(User, learner_id)
        assert learner.is_admin is False
        assert learner.current_level == 1


def test_profile_rejects_an_email_owned_by_another_user():
    client, _, _ = make_settings_client()

    response = client.put(
        "/api/users/profile",
        json={"email": "other@example.com"},
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "该邮箱已被其他账号使用"


def test_password_change_requires_the_current_password():
    client, testing_session, learner_id = make_settings_client()

    wrong = client.post(
        "/api/users/password",
        json={"current_password": "wrong-password", "new_password": "new-password-123"},
    )
    assert wrong.status_code == 400
    assert wrong.json()["detail"] == "当前密码不正确"

    changed = client.post(
        "/api/users/password",
        json={"current_password": "old-password", "new_password": "new-password-123"},
    )
    assert changed.status_code == 200
    assert changed.json() == {"message": "密码修改成功"}

    with testing_session() as db:
        learner = db.get(User, learner_id)
        assert UserService.verify_password("new-password-123", learner.password_hash)
        assert not UserService.verify_password("old-password", learner.password_hash)


def test_local_verification_frontend_origin_is_allowed():
    client, _, _ = make_settings_client()

    response = client.options(
        "/api/auth/register",
        headers={
            "Origin": "http://127.0.0.1:5175",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:5175"
