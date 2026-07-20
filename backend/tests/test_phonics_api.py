import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.main import app
from app.models.database import Base, get_db
from app.models.user import User
from app.routes.auth import get_current_user_dependency
from app.schemas.user import UserResponse


def make_test_context():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    user = User(
        username="api-phonics",
        email="api-phonics@example.com",
        password_hash="not-used",
        full_name="API Phonics",
        age=9,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    def override_db():
        session = TestingSessionLocal()
        try:
            yield session
        finally:
            session.close()

    async def override_user():
        return UserResponse.model_validate(user)

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_current_user_dependency] = override_user
    return TestClient(app), TestingSessionLocal, user


def make_test_client():
    return make_test_context()[0]


def test_phonics_curriculum_endpoint():
    client = make_test_client()

    response = client.get("/api/phonics/curriculum")

    assert response.status_code == 200
    body = response.json()
    assert body["units"]
    assert body["units"][0]["slug"] == "consonants-1"
    rules = [rule for unit in body["units"] for rule in unit["rules"]]
    by_slug = {rule["slug"]: rule for rule in rules}
    assert by_slug["consonants-1-p"]["sound_audio_url"] == "/audio/phonics/human/p.mp3"
    assert by_slug["consonants-1-p"]["sound_audio_kind"] == "human-recording"
    assert by_slug["word-endings-tion"]["sound_audio_url"] is None
    assert by_slug["word-endings-tion"]["sound_audio_kind"] == "anchor-word-only"


def test_phonics_session_answer_flow():
    client = make_test_client()

    start = client.post(
        "/api/phonics/session/start",
        json={"session_type": "adaptive", "target_count": 1},
    )
    assert start.status_code == 200
    session = start.json()

    answer = client.post(
        f"/api/phonics/session/{session['session_id']}/answer",
        json={"answer": session["current_item"]["expected_answer"], "response_time": 1.2},
    )

    assert answer.status_code == 200
    assert answer.json()["session_completed"] is True


def test_phonics_analyze_endpoint():
    client = make_test_client()

    response = client.get("/api/phonics/analyze", params={"word": "bright"})

    assert response.status_code == 200
    body = response.json()
    assert body["word"] == "bright"
    assert any(match["grapheme"] == "igh" for match in body["matches"])
    assert body["word_ipa"] == "/bɹaɪt/"
    assert body["pronunciation_hint"] == "布赖特"


def test_phonics_learning_path_endpoint():
    client = make_test_client()

    response = client.get("/api/phonics/learning-path")

    assert response.status_code == 200
    body = response.json()
    assert body["units"][0]["state"] == "current"
    assert body["teacher_plan"]["next_action"]


def test_foundation_api_validates_persists_and_isolates_users():
    client, session_factory, first_user = make_test_context()

    status = client.get("/api/phonics/foundation")
    assert status.status_code == 200
    body = status.json()
    assert [item["grapheme"] for item in body["items"]] == ["s", "a", "t", "p", "i", "n", "m", "d"]
    blocked_teacher = client.post(
        "/api/phonics/session/start",
        json={"session_type": "teacher", "target_count": 1},
    )
    assert blocked_teacher.status_code == 409

    rule_id = body["next_item"]["rule_id"]
    invalid = client.post(
        f"/api/phonics/foundation/{rule_id}/complete",
        json={"heard_count": 0, "repetition_count": 2},
    )
    assert invalid.status_code == 422

    completed = client.post(
        f"/api/phonics/foundation/{rule_id}/complete",
        json={"heard_count": 1, "repetition_count": 3},
    )
    repeated = client.post(
        f"/api/phonics/foundation/{rule_id}/complete",
        json={"heard_count": 2, "repetition_count": 4},
    )
    assert completed.status_code == 200
    assert repeated.status_code == 200
    assert repeated.json()["completed_count"] == 1

    curriculum = client.get("/api/phonics/curriculum").json()
    non_starter = next(
        rule for unit in curriculum["units"] for rule in unit["rules"]
        if rule["slug"] == "word-endings-tion"
    )
    rejected = client.post(
        f"/api/phonics/foundation/{non_starter['id']}/complete",
        json={"heard_count": 1, "repetition_count": 3},
    )
    assert rejected.status_code == 400

    starter_items = repeated.json()["items"]
    t_item = next(item for item in starter_items if item["grapheme"] == "t")
    missing_blend = client.post(
        f"/api/phonics/foundation/{t_item['rule_id']}/complete",
        json={"heard_count": 1, "repetition_count": 3, "blend_completed": False},
    )
    assert missing_blend.status_code == 400
    assert "动手拼词" in missing_blend.json()["detail"]

    for item in starter_items:
        response = client.post(
            f"/api/phonics/foundation/{item['rule_id']}/complete",
            json={
                "heard_count": 1,
                "repetition_count": 3,
                "blend_completed": bool(item["quick_blend"]),
            },
        )
        assert response.status_code == 200
    allowed_teacher = client.post(
        "/api/phonics/session/start",
        json={"session_type": "teacher", "target_count": 1},
    )
    assert allowed_teacher.status_code == 200

    db = session_factory()
    second_user = User(
        username="foundation-second",
        email="foundation-second@example.com",
        password_hash="not-used",
        full_name="Second Learner",
        age=9,
    )
    db.add(second_user)
    db.commit()
    db.refresh(second_user)
    second_response = UserResponse.model_validate(second_user)
    db.close()

    async def override_second_user():
        return second_response

    app.dependency_overrides[get_current_user_dependency] = override_second_user
    second_status = client.get("/api/phonics/foundation")
    assert second_status.status_code == 200
    assert second_status.json()["completed_count"] == 0


def test_current_session_endpoint_recovers_and_clears_completed_session():
    client = make_test_client()
    started = client.post(
        "/api/phonics/session/start",
        json={"session_type": "adaptive", "target_count": 1},
    ).json()

    recovered = client.get("/api/phonics/session/current")
    assert recovered.status_code == 200
    assert recovered.json()["session"]["session_id"] == started["session_id"]

    client.post(
        f"/api/phonics/session/{started['session_id']}/answer",
        json={"answer": started["current_item"]["expected_answer"]},
    )
    assert client.get("/api/phonics/session/current").json() == {"session": None}


def test_dashboard_uses_validated_daily_goal():
    client = make_test_client()

    response = client.get("/api/phonics/dashboard", params={"daily_goal": 25})
    invalid = client.get("/api/phonics/dashboard", params={"daily_goal": 61})

    assert response.status_code == 200
    assert response.json()["daily_goal"] == 25
    assert response.json()["daily_plan"]["remaining"] == 25
    assert invalid.status_code == 422


def test_pronunciation_attempt_endpoint_updates_summary_not_mastery():
    client = make_test_client()

    response = client.post(
        "/api/phonics/pronunciation-attempts",
        json={"target_word": "pat", "transcript": "pat", "is_recognized": True},
    )
    dashboard = client.get("/api/phonics/dashboard").json()

    assert response.status_code == 200
    assert response.json()["total_attempts"] == 1
    assert response.json()["recognized_attempts"] == 1
    assert dashboard["pronunciation"]["total_attempts"] == 1
    assert dashboard["mastered_rules"] == 0


def test_pronunciation_attempt_rejects_a_word_outside_the_course():
    client = make_test_client()

    response = client.post(
        "/api/phonics/pronunciation-attempts",
        json={"target_word": "notaword", "transcript": "notaword", "is_recognized": True},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "课程中没有这个练习词"
