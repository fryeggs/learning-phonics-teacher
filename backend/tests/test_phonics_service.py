import sys
import re
import json
from datetime import date, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker

from app.models.database import Base
from app.models.phonics import (
    PhonicsCertificationEvidence,
    PhonicsProgress,
    PhonicsRule,
    PhonicsSkillEvidence,
    PhonicsStudySession,
    PhonicsWord,
)
from app.models.user import User
from app.services.phonics_service import PhonicsService


def make_session():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    user = User(
        username="phonics-test",
        email="phonics-test@example.com",
        password_hash="not-used",
        full_name="Phonics Test",
        age=9,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return db, user


def test_seed_contains_pdf_course_sequence():
    db, _ = make_session()
    service = PhonicsService(db)

    service.ensure_seed_data()
    units = service.get_curriculum()

    assert {"consonants-1", "consonants-2", "short-vowels", "long-vowels-1", "split-digraphs"}.issubset(
        {unit["slug"] for unit in units}
    )
    assert {"consonant-digraphs", "alternate-vowels", "silent-letters", "word-endings", "tricky-words"}.issubset(
        {unit["slug"] for unit in units}
    )
    assert sum(len(unit["rules"]) for unit in units) >= 80


def test_seed_starts_with_a_productive_cumulative_sound_set():
    db, _ = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()

    ordered = db.query(PhonicsRule).order_by(PhonicsRule.lesson_order).limit(8).all()

    assert [rule.grapheme for rule in ordered] == ["s", "a", "t", "p", "i", "n", "m", "d"]
    assert {rule.rule_type for rule in ordered} == {"consonant", "short-vowel"}


def test_foundation_introduction_persists_without_mastery_evidence():
    db, user = make_session()
    service = PhonicsService(db)

    assert "phonics_introduction_progress" in Base.metadata.tables
    status = service.get_foundation_status(user.id)
    assert [item["grapheme"] for item in status["items"]] == ["s", "a", "t", "p", "i", "n", "m", "d"]
    assert status["next_item"]["grapheme"] == "s"

    service.complete_foundation_sound(
        user.id,
        status["next_item"]["rule_id"],
        heard_count=1,
        repetition_count=3,
    )
    restored = PhonicsService(db).get_foundation_status(user.id)

    assert restored["completed_count"] == 1
    assert restored["next_item"]["grapheme"] == "a"
    introduction_table = Base.metadata.tables["phonics_introduction_progress"]
    assert db.execute(select(func.count()).select_from(introduction_table)).scalar_one() == 1
    assert db.query(PhonicsProgress).count() == 0
    assert db.query(PhonicsSkillEvidence).count() == 0
    assert db.query(PhonicsCertificationEvidence).count() == 0


def test_pat_has_complete_cvc_sound_map_in_ipa():
    db, user = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()
    pat = (
        db.query(PhonicsWord)
        .join(PhonicsRule)
        .filter(PhonicsRule.grapheme == "p", PhonicsWord.word == "pat")
        .one()
    )

    assert pat.grapheme_segments.split("|") == ["p", "a", "t"]
    assert pat.phoneme_segments.split("|") == ["/p/", "/æ/", "/t/"]

    item = service._build_item(pat, "encoding")
    assert item["sound_map"] == [
        {"grapheme": "p", "phoneme": "/p/", "role": "consonant", "role_label": "辅音"},
        {"grapheme": "a", "phoneme": "/æ/", "role": "vowel", "role_label": "元音"},
        {"grapheme": "t", "phoneme": "/t/", "role": "consonant", "role_label": "辅音"},
    ]
    assert item["blend_text"] == "/p/ /æ/ /t/ → pat"


def test_representative_words_keep_multi_letter_codes_together():
    db, _ = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()

    expectations = {
        "ship": ("sh", "/ʃ/"),
        "rain": ("ai", "/eɪ/"),
        "cake": ("a_e", "/eɪ/"),
        "bird": ("ir", "/ɝ/"),
        "said": ("said", "/sɛd/"),
    }
    for word, (grapheme, phoneme) in expectations.items():
        row = (
            db.query(PhonicsWord)
            .join(PhonicsRule)
            .filter(PhonicsWord.word == word, PhonicsRule.grapheme == grapheme)
            .one()
        )
        pairs = list(zip(row.grapheme_segments.split("|"), row.phoneme_segments.split("|")))
        assert (grapheme, phoneme) in pairs


def test_all_seed_words_have_balanced_nonempty_sound_segments():
    db, _ = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()

    for word in db.query(PhonicsWord).all():
        graphemes = word.grapheme_segments.split("|")
        phonemes = word.phoneme_segments.split("|")
        assert len(graphemes) == len(phonemes), word.word
        assert all(graphemes), word.word
        assert all(phonemes), word.word
        assert "/?/" not in phonemes, word.word


def test_all_course_words_have_chinese_meanings():
    db, _ = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()

    for word in db.query(PhonicsWord).all():
        assert re.search(r"[\u4e00-\u9fff]", word.meaning), (word.word, word.meaning)
        assert "example word" not in word.meaning.lower(), word.word


def test_every_rule_has_a_playable_sound_asset_and_memory_tip():
    db, _ = make_session()
    service = PhonicsService(db)
    units = service.get_curriculum()
    for unit in units:
        for rule in unit["rules"]:
            assert "sound_audio_url" in rule
            assert re.search(r"[\u4e00-\u9fff]", rule["memory_tip"]), rule["slug"]


def test_seed_refreshes_corrected_existing_rule_content():
    db, _ = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()
    rule = db.query(PhonicsRule).filter(PhonicsRule.grapheme == "ur").first()
    rule.rule_summary = "stale content"
    db.commit()

    service.ensure_seed_data()
    db.refresh(rule)

    assert rule.rule_summary != "stale content"
    assert any(word.word == "turn" for word in rule.words)
    assert all(word.word != "sun" for word in rule.words)


def test_search_finds_grapheme_and_word():
    db, _ = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()

    by_grapheme = service.search("igh")
    by_word = service.search("cake")

    assert by_grapheme[0]["grapheme"] == "igh"
    assert by_word[0]["grapheme"] == "a_e"
    assert by_word[0]["words"][0]["word"] == "cake"


def test_answer_feedback_explains_spelling_and_updates_progress():
    db, user = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()
    session = service.start_session(user.id, "adaptive", 1)

    result = service.submit_answer(user.id, session["session_id"], "wrong")
    dashboard = service.get_dashboard(user.id)

    assert result["is_correct"] is False
    assert result["feedback"]["teacher_explanation"]
    assert result["feedback"]["next_step"]
    assert dashboard["needs_practice"] == 1


def test_analyze_unknown_word_returns_teacher_steps():
    db, _ = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()

    analysis = service.analyze_word("bright")

    assert analysis["word"] == "bright"
    assert any(match["grapheme"] == "igh" for match in analysis["matches"])
    assert analysis["teacher_steps"]
    assert "unknown_parts" in analysis


def test_split_digraph_replaces_conflicting_single_vowel_matches():
    db, _ = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()

    analysis = service.analyze_word("cake")

    assert any(match["grapheme"] == "a_e" for match in analysis["matches"])
    assert not any(
        match["grapheme"] in {"a", "e"} and match["start"] in {1, 3}
        for match in analysis["matches"]
    )


def test_analyzer_reports_ambiguity_coverage_and_tricky_words():
    db, _ = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()

    ambiguous = service.analyze_word("bread")
    tricky = service.analyze_word("said")

    ea = next(match for match in ambiguous["matches"] if match["text"] == "ea")
    assert set(ea["possible_phonemes"]) >= {"/iː/", "/ɛ/"}
    assert 0 < ambiguous["coverage_percent"] <= 100
    assert tricky["is_tricky"] is True
    assert tricky["matches"][0]["grapheme"] == "said"

    multisyllable = service.analyze_word("sunset")
    assert multisyllable["syllable_count_hint"] == 2
    assert multisyllable["syllable_steps"]


def test_adaptive_session_prioritizes_a_weak_word():
    db, user = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()
    first = service.start_session(user.id, "adaptive", 2)
    next_result = service.submit_answer(
        user.id,
        first["session_id"],
        first["current_item"]["expected_answer"],
    )
    weak_word = next_result["next_item"]["word"]
    service.submit_answer(user.id, first["session_id"], "wrong")

    retry = service.start_session(user.id, "adaptive", 1)

    assert retry["current_item"]["word"] == weak_word


def test_dashboard_tracks_daily_goal_streak_and_plan():
    db, user = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()
    session = service.start_session(user.id, "adaptive", 1)
    service.submit_answer(user.id, session["session_id"], session["current_item"]["expected_answer"])

    dashboard = service.get_dashboard(user.id)

    assert dashboard["completed_today"] == 1
    assert dashboard["daily_goal"] == 10
    assert dashboard["streak_days"] == 1
    assert dashboard["daily_plan"]["remaining"] == 9


def test_diagnostic_session_mixes_modes_and_units():
    db, user = make_session()
    service = PhonicsService(db)

    session = service.start_session(user.id, "diagnostic", 6)

    assert session["mode_counts"]["decoding"] >= 1
    assert session["mode_counts"]["encoding"] >= 1
    assert len(session["sampled_units"]) >= 2
    assert session["current_item"]["prompt_type"] == "decoding"


def test_skill_evidence_tracks_decoding_and_encoding_separately():
    db, user = make_session()
    service = PhonicsService(db)
    session = service.start_session(user.id, "diagnostic", 2)
    first = session["current_item"]

    service.submit_answer(user.id, session["session_id"], first["expected_answer"].strip("/"))
    evidence = service.get_skill_evidence(user.id)
    first_rule = next(item for item in evidence["rules"] if item["rule_id"] == first["rule_id"])

    assert first_rule["decoding"]["total_attempts"] == 1
    assert first_rule["encoding"]["total_attempts"] == 0
    assert first_rule["is_secure"] is False


def test_learning_path_requires_both_directions_before_unlocking_next_unit():
    db, user = make_session()
    service = PhonicsService(db)
    session = service.start_session(user.id, "diagnostic", 2)
    first = session["current_item"]
    service.submit_answer(user.id, session["session_id"], first["expected_answer"])

    path = service.get_learning_path(user.id)

    assert path["units"][0]["state"] == "current"
    assert path["units"][1]["state"] == "locked"
    assert path["teacher_plan"]["missing_direction"] == "encoding"


def test_teacher_session_focuses_one_rule_and_mixes_both_directions():
    db, user = make_session()
    service = PhonicsService(db)

    session = service.start_session(user.id, "teacher", 6)
    items = service.get_active_session_items(session["session_id"])

    assert len({item["rule_id"] for item in items}) == 1
    assert {item["prompt_type"] for item in items} == {"decoding", "encoding"}
    assert len({item["word_id"] for item in items}) >= 2


def test_decoding_item_has_three_playable_curriculum_sound_choices():
    db, user = make_session()
    service = PhonicsService(db)

    session = service.start_session(user.id, "teacher", 1)
    item = session["current_item"]
    choices = item["answer_choices"]

    assert item["prompt_type"] == "decoding"
    assert len(choices) == 3
    assert len({choice["value"] for choice in choices}) == 3
    assert sum(choice["value"] == item["expected_answer"] for choice in choices) == 1
    correct = next(choice for choice in choices if choice["value"] == item["expected_answer"])
    assert correct["anchor_word"] != item["word"]
    assert all(choice["anchor_word"] and choice["anchor_meaning"] for choice in choices)
    assert all(choice["sound_audio_url"] or choice["sound_audio_kind"] == "anchor-word-only" for choice in choices)


def test_decoding_choice_value_is_accepted_by_existing_answer_flow():
    db, user = make_session()
    service = PhonicsService(db)
    session = service.start_session(user.id, "teacher", 1)
    item = session["current_item"]

    correct_choice = next(
        choice for choice in item["answer_choices"]
        if choice["value"] == item["expected_answer"]
    )
    result = service.submit_answer(user.id, session["session_id"], correct_choice["value"])

    assert result["is_correct"] is True


def test_same_day_answers_do_not_certify_retention():
    db, user = make_session()
    service = PhonicsService(db)
    session = service.start_session(user.id, "teacher", 6)

    for item in service.get_active_session_items(session["session_id"]):
        service.submit_answer(user.id, session["session_id"], item["expected_answer"], used_hint=False)

    first_rule = service.get_skill_evidence(user.id)["rules"][0]
    assert first_rule["is_secure"] is False
    assert first_rule["certification_stage"] == "retention_due"


def test_teacher_plan_advances_past_a_same_day_retention_wait():
    db, user = make_session()
    service = PhonicsService(db)
    session = service.start_session(user.id, "teacher", 6)
    first_rule_id = session["current_item"]["rule_id"]
    for item in service.get_active_session_items(session["session_id"]):
        service.submit_answer(user.id, session["session_id"], item["expected_answer"], used_hint=False)

    plan = service.get_learning_path(user.id)["teacher_plan"]

    assert plan["rule_id"] != first_rule_id
    assert plan["plan_stage"] == "independent_practice"
    assert "学习新规则" in plan["next_action"]


def test_teacher_plan_prioritizes_retention_once_it_is_due_on_a_later_day():
    db, user = make_session()
    service = PhonicsService(db)
    session = service.start_session(user.id, "teacher", 6)
    first_rule_id = session["current_item"]["rule_id"]
    for item in service.get_active_session_items(session["session_id"]):
        service.submit_answer(user.id, session["session_id"], item["expected_answer"], used_hint=False)
    rows = db.query(PhonicsCertificationEvidence).filter(
        PhonicsCertificationEvidence.user_id == user.id,
        PhonicsCertificationEvidence.rule_id == first_rule_id,
    ).all()
    for row in rows:
        row.first_independent_date = date.today() - timedelta(days=1)
    db.commit()

    plan = service.get_learning_path(user.id)["teacher_plan"]

    assert plan["rule_id"] == first_rule_id
    assert plan["plan_stage"] == "retention_due"
    assert "跨天复测" in plan["next_action"]


def test_teacher_session_falls_back_to_maintenance_after_all_rules_are_secure():
    db, user = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()
    for rule in db.query(PhonicsRule).all():
        for mode in ("decoding", "encoding"):
            db.add(PhonicsCertificationEvidence(
                user_id=user.id,
                rule_id=rule.id,
                skill_mode=mode,
                independent_correct=3,
                distinct_word_ids="1,2",
                first_independent_date=date.today() - timedelta(days=1),
                retention_confirmed=True,
            ))
    db.commit()

    session = service.start_session(user.id, "teacher", 2)

    assert session["total_items"] == 2
    assert session["current_item"]["word"]


def test_guided_answers_do_not_count_as_independent_mastery():
    db, user = make_session()
    service = PhonicsService(db)
    session = service.start_session(user.id, "teacher", 2)

    for item in service.get_active_session_items(session["session_id"]):
        service.submit_answer(user.id, session["session_id"], item["expected_answer"], used_hint=True)

    first_rule = service.get_skill_evidence(user.id)["rules"][0]
    assert first_rule["decoding"]["independent_correct"] == 0
    assert first_rule["encoding"]["independent_correct"] == 0


def test_dashboard_never_uses_legacy_two_answer_mastery_as_certification():
    db, user = make_session()
    service = PhonicsService(db)
    for _ in range(2):
        session = service.start_session(user.id, "adaptive", 1)
        service.submit_answer(user.id, session["session_id"], session["current_item"]["expected_answer"])

    dashboard = service.get_dashboard(user.id)
    progress = service.get_progress(user.id)

    assert dashboard["mastered_rules"] == 0
    assert progress["units"][0]["counts"]["mastered"] == 0


def test_active_session_is_recovered_from_database_by_a_new_service_instance():
    db, user = make_session()
    first_service = PhonicsService(db)
    started = first_service.start_session(user.id, "teacher", 2)

    recovered = PhonicsService(db).get_current_session(user.id)

    assert recovered["session_id"] == started["session_id"]
    assert recovered["current_item"]["word"] == started["current_item"]["word"]
    assert recovered["progress"] == started["progress"]


def test_recovered_legacy_session_is_upgraded_with_decoding_choices():
    db, user = make_session()
    service = PhonicsService(db)
    started = service.start_session(user.id, "teacher", 2)
    row = db.query(PhonicsStudySession).filter(
        PhonicsStudySession.session_id == started["session_id"]
    ).one()
    items = json.loads(row.items_json)
    for item in items:
        item.pop("answer_choices", None)
    row.items_json = json.dumps(items, ensure_ascii=False)
    db.commit()

    recovered = PhonicsService(db).get_current_session(user.id)

    assert len(recovered["current_item"]["answer_choices"]) == 3
    persisted = json.loads(row.items_json)
    assert len(persisted[0]["answer_choices"]) == 3


def test_active_session_is_private_and_disappears_after_completion():
    db, user = make_session()
    other = User(
        username="other-learner",
        email="other-learner@example.com",
        password_hash="not-used",
        full_name="Other Learner",
        age=10,
    )
    db.add(other)
    db.commit()
    db.refresh(other)
    service = PhonicsService(db)
    started = service.start_session(user.id, "teacher", 1)

    assert service.get_current_session(other.id) is None
    with pytest.raises(ValueError, match="Session not found"):
        service.submit_answer(other.id, started["session_id"], started["current_item"]["expected_answer"])

    service.submit_answer(user.id, started["session_id"], started["current_item"]["expected_answer"])
    assert PhonicsService(db).get_current_session(user.id) is None


def test_pronunciation_attempt_is_recorded_without_changing_mastery_evidence():
    db, user = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()
    before = service.get_skill_evidence(user.id)

    summary = service.record_pronunciation_attempt(user.id, "pat", "pat", True)

    assert summary["total_attempts"] == 1
    assert summary["recognized_attempts"] == 1
    assert service.get_pronunciation_summary(user.id)["latest"]["target_word"] == "pat"
    assert service.get_pronunciation_summary(user.id)["latest"]["transcript"] == "pat"
    assert service.get_skill_evidence(user.id) == before


def test_current_session_lookup_initializes_a_fresh_database(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'fresh.db'}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    User.__table__.create(bind=engine)
    db = TestingSessionLocal()
    user = User(
        username="fresh-learner",
        email="fresh-learner@example.com",
        password_hash="not-used",
        full_name="Fresh Learner",
        age=8,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    assert PhonicsService(db).get_current_session(user.id) is None


def test_pronunciation_attempt_rejects_words_outside_the_course():
    db, user = make_session()
    service = PhonicsService(db)

    with pytest.raises(ValueError, match="课程中没有这个练习词"):
        service.record_pronunciation_attempt(user.id, "notaword", "notaword", True)
