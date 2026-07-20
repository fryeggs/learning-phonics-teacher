import sys
import re
import json
from datetime import date, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import create_engine, event, func, select
from sqlalchemy.orm import sessionmaker

from app.models.database import Base
from app.models.phonics import (
    PhonicsCertificationEvidence,
    PhonicsDailyActivity,
    PhonicsProgress,
    PhonicsRule,
    PhonicsSkillEvidence,
    PhonicsStudySession,
    PhonicsWord,
)
from app.models.user import User
from app.data.phonics_stories import DECODABLE_STORIES
from app.data.phonics_seed import STARTER_PRACTICE_WORDS
from app.services.phonics_curriculum import PhonicsCurriculumCatalog
from app.services.phonics_analysis import segment_role
from app.services.phonics_dashboard import PhonicsDashboardProjector
from app.services.phonics_foundation import PhonicsFoundationService
from app.services.phonics_lesson_builder import PhonicsLessonBuilder
from app.services.phonics_progress_writer import PhonicsProgressWriter
from app.services.phonics_session_evaluator import PhonicsSessionEvaluator
from app.services.phonics_service import PhonicsService
from app.services.phonics_word_selector import PhonicsWordSelector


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


def run_with_sql_capture(db, action):
    engine = db.get_bind()
    statements = []

    def capture_statement(
        _connection,
        _cursor,
        statement,
        _parameters,
        _context,
        _executemany,
    ):
        statements.append(" ".join(statement.lower().split()))

    event.listen(engine, "before_cursor_execute", capture_statement)
    try:
        result = action()
    finally:
        event.remove(engine, "before_cursor_execute", capture_statement)
    return result, statements


def phonics_reference_read_counts(statements):
    selects = [statement for statement in statements if statement.startswith("select")]
    return {
        "rules": sum(" from phonics_rules" in statement for statement in selects),
        "words": sum(" from phonics_words" in statement for statement in selects),
    }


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
    assert status["items"][0]["quick_blend"] is None
    assert status["items"][1]["quick_blend"] is None
    introduced = set()
    for item in status["items"]:
        introduced.add(item["grapheme"])
        quick_blend = item["quick_blend"]
        if quick_blend:
            assert set(quick_blend["grapheme_segments"]).issubset(introduced)
            assert quick_blend["word_ipa"].startswith("/")
            chain = quick_blend["word_chain"]
            if chain:
                index = chain["changed_index"]
                assert chain["after_grapheme"] == item["grapheme"]
                assert chain["from_grapheme_segments"][index] == chain["before_grapheme"]
                assert quick_blend["grapheme_segments"][index] == chain["after_grapheme"]
                assert sum(
                    before != after
                    for before, after in zip(
                        chain["from_grapheme_segments"],
                        quick_blend["grapheme_segments"],
                    )
                ) == 1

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


def test_foundation_quick_blend_requires_a_real_hands_on_word_change():
    db, user = make_session()
    service = PhonicsService(db)
    status = service.get_foundation_status(user.id)

    for item in status["items"][:2]:
        service.complete_foundation_sound(user.id, item["rule_id"], 1, 3)

    target = service.get_foundation_status(user.id)["next_item"]
    assert target["grapheme"] == "t"
    assert target["quick_blend"]["word"] == "sat"
    with pytest.raises(ValueError, match="动手拼词"):
        service.complete_foundation_sound(user.id, target["rule_id"], 1, 3, blend_completed=False)

    completed = service.complete_foundation_sound(user.id, target["rule_id"], 1, 3, blend_completed=True)
    assert completed["completed_count"] == 3


def test_focused_foundation_service_matches_the_public_facade_and_persists_for_it():
    db, user = make_session()
    facade = PhonicsService(db)
    facade_status = facade.get_foundation_status(user.id)
    foundation = PhonicsFoundationService(db)

    assert foundation.get_status(user.id) == facade_status

    first = facade_status["next_item"]
    focused_status = foundation.complete(user.id, first["rule_id"], 1, 3)

    assert focused_status == facade.get_foundation_status(user.id)
    assert focused_status["completed_count"] == 1
    assert db.query(PhonicsProgress).count() == 0
    assert db.query(PhonicsSkillEvidence).count() == 0


def test_starter_rules_have_three_cumulative_words_for_both_learning_directions():
    db, _ = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()

    for grapheme, expected_words in STARTER_PRACTICE_WORDS.items():
        rule = db.query(PhonicsRule).filter(
            PhonicsRule.grapheme == grapheme,
            PhonicsRule.lesson_order <= 8,
        ).one()
        ordered_words = PhonicsWordSelector.ordered_practice_words(rule)
        actual = [word.word for word in ordered_words]
        assert actual[:3] == expected_words
        assert len(set(actual[:3])) == 3
        assert all(
            word.to_dict()["word_ipa"].startswith("/")
            for word in ordered_words[:3]
        )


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

    item = PhonicsLessonBuilder(db, service.word_analyzer).build_item(
        pat,
        "encoding",
    )
    assert [
        {key: segment[key] for key in ("grapheme", "phoneme", "role", "role_label")}
        for segment in item["sound_map"]
    ] == [
        {"grapheme": "p", "phoneme": "/p/", "role": "consonant", "role_label": "辅音"},
        {"grapheme": "a", "phoneme": "/æ/", "role": "vowel", "role_label": "元音"},
        {"grapheme": "t", "phoneme": "/t/", "role": "consonant", "role_label": "辅音"},
    ]
    assert all(segment["sound_hint"] for segment in item["sound_map"])
    assert item["blend_text"] == "/p/ /æ/ /t/ → pat"
    assert item["word_ipa"] == "/pæt/"


def test_lesson_builder_matches_public_feedback_contracts():
    db, user = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()
    pat = db.query(PhonicsWord).filter(PhonicsWord.word == "pat").one()
    builder = PhonicsLessonBuilder(db, service.word_analyzer)

    for prompt_type in ("encoding", "decoding"):
        assert builder.build_item(pat, prompt_type)["prompt_type"] == prompt_type

    session = service.start_session(user.id, "adaptive", 1)
    expected_feedback = builder.feedback(session["current_item"], "wrong", False)
    result = service.submit_answer(user.id, session["session_id"], "wrong")

    assert result["feedback"] == expected_feedback
    story = builder.build_story_item(pat.rule)
    assert story["prompt_type"] == "comprehension"
    assert story["story"]["word_help"]
    assert builder.normalize_answer(" /p/ ", "decoding") == "p"


def test_word_selector_matches_public_diagnostic_teacher_and_adaptive_sessions():
    db, user = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()
    selector = PhonicsWordSelector(db, service.progress_reader)

    expected_diagnostic = selector.select_diagnostic_words(6, "some")
    diagnostic = service.start_session(
        user.id,
        "diagnostic",
        6,
        learner_stage="some",
    )
    diagnostic_items = service.get_active_session_items(diagnostic["session_id"])
    assert [item["word_id"] for item in diagnostic_items] == [
        word.id for word in expected_diagnostic
    ]

    expected_teacher = selector.select_teacher_words(user.id, 6)
    teacher = service.start_session(user.id, "teacher", 6)
    teacher_items = [
        item
        for item in service.get_active_session_items(teacher["session_id"])
        if item.get("word_id")
    ]
    assert [
        (item["word_id"], item["practice_kind"])
        for item in teacher_items
    ] == [(word.id, practice_kind) for word, practice_kind in expected_teacher]

    expected_adaptive = selector.select_words(user.id, "adaptive", 4)
    adaptive = service.start_session(user.id, "adaptive", 4)
    adaptive_items = service.get_active_session_items(adaptive["session_id"])
    assert [item["word_id"] for item in adaptive_items] == [
        word.id for word in expected_adaptive
    ]

def test_session_evaluator_matches_real_repair_and_completion_results():
    db, user = make_session()
    service = PhonicsService(db)
    repair_session = service.start_session(user.id, "adaptive", 1)
    original_items = service.get_active_session_items(repair_session["session_id"])
    source_item = original_items[0]
    evaluator = PhonicsSessionEvaluator(db, service.progress_reader)
    lesson_builder = PhonicsLessonBuilder(db, service.word_analyzer)
    repair_id = f"{source_item['rule_id']}:{source_item['prompt_type']}"
    expected_check = evaluator.build_repair_exit_check(
        source_item,
        original_items,
        repair_id,
        lesson_builder,
    )

    service.submit_answer(user.id, repair_session["session_id"], "wrong")
    repaired_items = service.get_active_session_items(repair_session["session_id"])
    assert repaired_items[-1] == expected_check

    completion_session = service.start_session(user.id, "adaptive", 1)
    completion = service.submit_answer(
        user.id,
        completion_session["session_id"],
        completion_session["current_item"]["expected_answer"],
    )
    row = (
        db.query(PhonicsStudySession)
        .filter(PhonicsStudySession.session_id == completion_session["session_id"])
        .one()
    )
    expected_summary = PhonicsSessionEvaluator.build_summary(
        json.loads(row.items_json),
        json.loads(row.answers_json),
        row.correct_count,
        completion["feedback"],
    )
    assert completion["summary"] == expected_summary


def test_segment_roles_follow_sound_units_instead_of_literal_vowel_letters():
    assert segment_role("y", "/iː/") == {"role": "vowel", "role_label": "元音"}
    assert segment_role("igh", "/aɪ/") == {"role": "vowel-team", "role_label": "元音字母组合"}
    assert segment_role("sh", "/ʃ/") == {"role": "consonant-team", "role_label": "辅音字母组合"}
    assert segment_role("tion", "/ʃən/", rule_type="word-ending") == {
        "role": "ending",
        "role_label": "固定词尾",
    }
    assert segment_role("e", "/∅/") == {"role": "silent", "role_label": "不发音字母"}
    assert segment_role("said", "/sɛd/", is_tricky=True) == {
        "role": "irregular",
        "role_label": "不规则词",
    }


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

    service.ensure_seed_data(force=True)
    db.refresh(rule)

    assert rule.rule_summary != "stale content"
    assert any(word.word == "turn" for word in rule.words)
    assert all(word.word != "sun" for word in rule.words)


def test_seed_refresh_is_cached_during_requests_and_can_be_forced():
    db, _ = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()
    rule = db.query(PhonicsRule).filter(PhonicsRule.grapheme == "ur").first()
    rule.rule_summary = "manual test value"
    db.commit()

    service.ensure_seed_data()
    db.refresh(rule)
    assert rule.rule_summary == "manual test value"

    service.ensure_seed_data(force=True)
    db.refresh(rule)
    assert rule.rule_summary != "manual test value"


def test_search_finds_grapheme_and_word():
    db, _ = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()

    by_grapheme = service.search("igh")
    by_word = service.search("cake")

    assert by_grapheme[0]["grapheme"] == "igh"
    assert by_word[0]["grapheme"] == "a_e"
    assert by_word[0]["words"][0]["word"] == "cake"


def test_curriculum_catalog_matches_facade_and_batches_rule_words():
    db, _ = make_session()
    facade = PhonicsService(db)
    catalog = PhonicsCurriculumCatalog(db)
    catalog.ensure_seed_data()

    assert catalog.get_curriculum() == facade.get_curriculum()
    assert catalog.search("igh") == facade.search("igh")
    assert catalog.search("cake") == facade.search("cake")

    queries = []

    def record_query(*_args):
        queries.append(1)

    event.listen(db.get_bind(), "before_cursor_execute", record_query)
    try:
        db.expire_all()
        catalog.get_curriculum()
        assert len(queries) == 2
        queries.clear()
        db.expire_all()
        catalog.search("")
        assert len(queries) == 2
    finally:
        event.remove(db.get_bind(), "before_cursor_execute", record_query)


def test_curriculum_catalog_preserves_cached_and_forced_commit_boundaries():
    db, _ = make_session()
    catalog = PhonicsCurriculumCatalog(db)
    catalog.ensure_seed_data()
    commits = []

    def record_commit(_session):
        commits.append(1)

    event.listen(db, "after_commit", record_commit)
    try:
        catalog.ensure_seed_data()
        assert commits == []
        catalog.ensure_seed_data(force=True)
        assert commits == [1]
    finally:
        event.remove(db, "after_commit", record_commit)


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


def test_service_facade_and_reusable_analyzer_return_identical_contracts():
    db, _ = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()

    for word in ("cake", "said", "bright", "claude", "plough"):
        assert service.analyze_word(word) == service.word_analyzer.analyze(word)


def test_analyzer_rejects_input_without_an_english_word():
    db, _ = make_session()
    service = PhonicsService(db)

    with pytest.raises(ValueError, match="Word is required"):
        service.analyze_word("中文123")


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


def test_heuristic_analysis_never_assigns_one_letter_to_two_sound_units():
    db, _ = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()

    analysis = service.analyze_word("jaude")
    assigned = [
        position
        for match in analysis["matches"]
        for position in match.get("positions", range(match["start"], match["end"]))
    ]

    assert len(assigned) == len(set(assigned))
    assert analysis["analysis_source"] == "rule-heuristic"
    assert analysis["confidence"] == "review"
    assert analysis["unknown_parts"] == [{"text": "a", "start": 1, "end": 2}]


def test_analyzer_reports_ambiguity_coverage_and_tricky_words():
    db, _ = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()

    ambiguous = service.analyze_word("bead")
    tricky = service.analyze_word("said")

    ea = next(match for match in ambiguous["matches"] if match["text"] == "ea")
    assert set(ea["possible_phonemes"]) >= {"/iː/", "/ɛ/"}
    assert 0 < ambiguous["coverage_percent"] <= 100
    assert tricky["is_tricky"] is True
    assert tricky["matches"][0]["grapheme"] == "said"

    multisyllable = service.analyze_word("sunset")
    assert multisyllable["syllable_count_hint"] == 2
    assert multisyllable["syllable_steps"]


def test_analyzer_prefers_curated_course_word_sound_maps():
    db, _ = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()

    expectations = {
        "bread": [("b", "/b/"), ("r", "/ɹ/"), ("ea", "/ɛ/"), ("d", "/d/")],
        "book": [("b", "/b/"), ("oo", "/ʊ/"), ("k", "/k/")],
        "city": [("c", "/s/"), ("i", "/ɪ/"), ("t", "/t/"), ("y", "/iː/")],
        "claude": [("c", "/k/"), ("l", "/l/"), ("au", "/ɔː/"), ("d", "/d/"), ("e", "/∅/")],
        "table": [("t", "/t/"), ("a", "/eɪ/"), ("b", "/b/"), ("le", "/əl/")],
        "wanted": [("w", "/w/"), ("a", "/ɑ/"), ("n", "/n/"), ("t", "/t/"), ("ed", "/ɪd/")],
    }
    for word, expected in expectations.items():
        analysis = service.analyze_word(word)
        actual = [(match["grapheme"], match["phoneme"]) for match in analysis["matches"]]
        assert actual == expected, word
        assert analysis["analysis_source"] == "curated-course-word"
        assert analysis["confidence"] == "high"
        assert all(match["positions"] for match in analysis["matches"])
        assert all(len(match["possible_phonemes"]) == 1 for match in analysis["matches"])
        assert analysis["pronunciation_hint"]
        assert "/" not in analysis["pronunciation_hint"]

    people = service.analyze_word("people")
    assert people["is_tricky"] is True
    assert len(people["matches"]) == 1
    assert people["matches"][0]["role"] == "irregular"
    assert people["pronunciation_hint"] == "皮普尔"

    cake = service.analyze_word("cake")
    split = next(match for match in cake["matches"] if match["grapheme"] == "a_e")
    assert split["positions"] == [1, 3]
    assert split["role"] == "vowel-team"
    assert split["role_label"] == "分离元音组合"
    assert split["text"] == "a…e"

    claude = service.analyze_word("claude")
    assert claude["pronunciation_hint"] == "克劳德"
    assert claude["syllable_count_hint"] == 1
    assert claude["blend_text"] == "/k/ · /l/ · /ɔː/ · /d/ → claude"
    assert claude["word_ipa"] == "/klɔːd/"
    assert [len(claude[key]) for key in ("teacher_steps", "spelling_steps")] == [3, 3]
    assert not any("/" in step for step in claude["teacher_steps"] + claude["spelling_steps"])
    assert claude["teacher_steps"][-1] == "连读：按顺序把 4 个声音滑在一起，读出 claude。"
    assert all(match["sound_hint"] for match in claude["matches"])

    pat = service.analyze_word("pat")
    assert pat["pronunciation_hint"] == "帕特"

    bright = service.analyze_word("bright")
    assert bright["pronunciation_hint"] == "布赖特"

    city = service.analyze_word("city")
    assert city["pronunciation_hint"] == "西提"

    unseen = service.analyze_word("plough")
    assert unseen["analysis_source"] == "rule-heuristic"
    assert unseen["confidence"] == "review"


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
    for item in service.get_foundation_status(user.id)["items"]:
        service.complete_foundation_sound(
            user.id,
            item["rule_id"],
            1,
            3,
            blend_completed=bool(item["quick_blend"]),
        )
    session = service.start_session(user.id, "adaptive", 1)
    service.submit_answer(user.id, session["session_id"], session["current_item"]["expected_answer"])

    dashboard = service.get_dashboard(user.id)

    assert dashboard["completed_today"] == 1
    assert dashboard["daily_goal"] == 10
    assert dashboard["streak_days"] == 1
    assert dashboard["daily_plan"]["remaining"] == 9


def test_dashboard_projector_matches_the_public_facade_without_writes():
    db, user = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()
    curriculum = service.get_curriculum()
    projector = PhonicsDashboardProjector(db, service.progress_reader)
    commits = []

    def record_commit(_session):
        commits.append(1)

    event.listen(db, "after_commit", record_commit)
    try:
        assert projector.pronunciation_summary(
            user.id
        ) == service.get_pronunciation_summary(user.id)
        assert projector.dashboard(user.id, 7) == service.get_dashboard(user.id, 7)
        assert projector.progress(user.id, curriculum) == service.get_progress(user.id)
    finally:
        event.remove(db, "after_commit", record_commit)

    assert commits == []


def test_dashboard_describes_the_actual_next_foundation_sound_before_word_lessons():
    db, user = make_session()
    service = PhonicsService(db)
    status = service.get_foundation_status(user.id)
    service.complete_foundation_sound(user.id, status["next_item"]["rule_id"], 1, 3)

    dashboard = service.get_dashboard(user.id)

    assert dashboard["foundation"] == {"completed_count": 1, "total_count": 8, "is_complete": False}
    assert dashboard["today_mission"]["focus_grapheme"] == "a"
    assert dashboard["today_mission"]["steps"] == ["听真人示范音", "听一个例词", "开麦跟读 3 次", "完成这个音"]
    assert "rat" in dashboard["weekly_report"]["home_activity"]
    assert "sun" not in dashboard["weekly_report"]["home_activity"]


def test_dashboard_adds_the_hands_on_step_when_the_first_word_chain_unlocks():
    db, user = make_session()
    service = PhonicsService(db)
    status = service.get_foundation_status(user.id)
    for item in status["items"][:2]:
        service.complete_foundation_sound(user.id, item["rule_id"], 1, 3)

    dashboard = service.get_dashboard(user.id)

    assert dashboard["today_mission"]["focus_grapheme"] == "t"
    assert "动手换/摆一个音" in dashboard["today_mission"]["steps"]
    assert "sat" in dashboard["weekly_report"]["home_activity"]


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
    assert evidence == service.progress_reader.skill_evidence(user.id)


def test_progress_writer_persists_guided_work_without_independent_certification():
    db, user = make_session()
    facade = PhonicsService(db)
    facade.ensure_seed_data()
    word = db.query(PhonicsWord).order_by(PhonicsWord.id).first()
    writer = PhonicsProgressWriter(db)

    writer.record_attempt(
        user.id,
        {
            "rule_id": word.rule_id,
            "word_id": word.id,
            "prompt_type": "decoding",
        },
        True,
        used_hint=True,
        response_time=30,
    )

    progress = db.query(PhonicsProgress).one()
    skill = db.query(PhonicsSkillEvidence).one()
    certification = db.query(PhonicsCertificationEvidence).one()
    activity = db.query(PhonicsDailyActivity).one()
    assert progress.needs_practice is True
    assert progress.next_review is not None
    assert skill.correct_count == 1
    assert certification.independent_correct == 0
    assert certification.distinct_word_ids == ""
    assert activity.attempts == 1
    assert activity.correct_answers == 1


def test_answer_submission_preserves_the_four_existing_commit_boundaries():
    db, user = make_session()
    service = PhonicsService(db)
    session = service.start_session(user.id, "adaptive", 1)
    commits = []

    def record_commit(_session):
        commits.append(1)

    event.listen(db, "after_commit", record_commit)
    try:
        service.submit_answer(
            user.id,
            session["session_id"],
            session["current_item"]["expected_answer"],
            response_time=4,
            used_hint=False,
        )
    finally:
        event.remove(db, "after_commit", record_commit)

    assert len(commits) == 4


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
    assert path == service.progress_reader.learning_path(user.id)


def test_learning_path_reuses_one_active_rule_snapshot():
    db, user = make_session()
    service = PhonicsService(db)
    service.ensure_seed_data()
    user_id = user.id

    path, statements = run_with_sql_capture(
        db,
        lambda: service.progress_reader.learning_path(user_id),
    )

    selects = [statement for statement in statements if statement.startswith("select")]
    assert [unit["slug"] for unit in path["units"]] == [
        "starter",
        "short-vowels",
        "consonant-teams",
        "long-vowels",
        "complex-vowels",
        "endings",
    ]
    assert sum(" from phonics_rules" in statement for statement in selects) == 1
    assert sum(" from phonics_skill_evidence" in statement for statement in selects) == 1
    assert sum(" from phonics_certification_evidence" in statement for statement in selects) == 1
    assert len(selects) == 3


def test_teacher_session_mixes_focus_recall_transfer_and_finishes_with_a_story():
    db, user = make_session()
    service = PhonicsService(db)

    session = service.start_session(user.id, "teacher", 6)
    items = service.get_active_session_items(session["session_id"])

    word_items = [item for item in items if item["prompt_type"] in {"decoding", "encoding"}]
    story = items[-1]

    assert {item["prompt_type"] for item in word_items} == {"decoding", "encoding"}
    assert len({item["word_id"] for item in word_items}) >= 2
    assert {item["practice_kind"] for item in word_items} >= {"focus", "recall", "transfer"}
    assert story["prompt_type"] == "comprehension"
    assert story["story"]["sentences"]
    assert len(story["answer_choices"]) >= 2
    assert story["lesson_stage"] == "story"


def test_first_teacher_session_uses_only_the_reviewed_starter_word_bank():
    db, user = make_session()
    service = PhonicsService(db)

    session = service.start_session(user.id, "teacher", 10)
    items = service.get_active_session_items(session["session_id"])
    reviewed_words = {word for words in STARTER_PRACTICE_WORDS.values() for word in words}
    word_items = [item for item in items if item["prompt_type"] in {"decoding", "encoding"}]

    assert word_items
    assert {item["word"] for item in word_items}.issubset(reviewed_words)
    for item in word_items:
        if item["practice_kind"] in {"focus", "transfer"}:
            assert item["word"] in STARTER_PRACTICE_WORDS[item["grapheme"]]


def test_teacher_transfer_reuses_the_current_taught_rule_in_a_new_word():
    db, user = make_session()
    service = PhonicsService(db)

    focus_rule_id = service.get_learning_path(user.id)["teacher_plan"]["rule_id"]
    session = service.start_session(user.id, "teacher", 6)
    items = service.get_active_session_items(session["session_id"])
    transfer_items = [item for item in items if item.get("practice_kind") == "transfer"]

    assert transfer_items
    assert {item["rule_id"] for item in transfer_items} == {focus_rule_id}


def test_story_comprehension_never_changes_phonics_certification():
    db, user = make_session()
    service = PhonicsService(db)
    session = service.start_session(user.id, "teacher", 4)
    items = service.get_active_session_items(session["session_id"])

    for item in items[:-1]:
        service.submit_answer(user.id, session["session_id"], item["expected_answer"])
    before = service.get_skill_evidence(user.id)
    story_result = service.submit_answer(user.id, session["session_id"], items[-1]["expected_answer"])

    assert story_result["session_completed"] is True
    assert service.get_skill_evidence(user.id) == before


def test_curated_story_words_are_mapped_or_explicitly_marked_as_heart_words():
    db, _ = make_session()
    service = PhonicsService(db)

    assert len(DECODABLE_STORIES) >= 10
    for story in DECODABLE_STORIES:
        heart_words = set(story["heart_words"])
        assert len(heart_words) <= 3, story["id"]
        for sentence in story["sentences"]:
            for token in re.findall(r"[A-Za-z']+", sentence.lower()):
                if token in heart_words:
                    continue
                analysis = service.analyze_word(token)
                assert not analysis["unknown_parts"], (story["id"], token, analysis["unknown_parts"])
                used_orders = [
                    db.query(PhonicsRule).filter(PhonicsRule.id == match["rule_id"]).one().lesson_order
                    for match in analysis["matches"]
                    if match["rule_id"]
                ]
                assert max(used_orders or [0]) <= story["unlock_order"], (
                    story["id"], token, used_orders, story["unlock_order"]
                )


def test_wrong_word_answer_gets_immediate_guidance_and_one_delayed_different_word_check():
    db, user = make_session()
    service = PhonicsService(db)
    session = service.start_session(user.id, "teacher", 3)
    first = session["current_item"]

    result = service.submit_answer(user.id, session["session_id"], "wrong", response_time=30)
    retry = result["next_item"]

    assert result["feedback"]["focused_segment"]["grapheme"]
    assert result["feedback"]["category"] in {
        "wrong_sound", "missing_sound", "extra_sound", "letter_order", "spelling_choice"
    }
    assert retry["is_scaffolded"] is True
    assert retry["used_hint_required"] is True
    assert retry["word"] == first["word"]
    assert retry["repair_phase"] == "guided"

    updated_items = service.get_active_session_items(session["session_id"])
    exit_checks = [item for item in updated_items if item.get("repair_phase") == "independent_check"]
    assert len(exit_checks) == 1
    exit_check = exit_checks[0]
    assert exit_check["word"] != first["word"]
    assert exit_check["rule_id"] == first["rule_id"]
    assert exit_check["prompt_type"] == first["prompt_type"]
    assert exit_check["is_scaffolded"] is False
    assert exit_check["used_hint_required"] is False
    assert updated_items[-1] == exit_check

    retry_result = service.submit_answer(user.id, session["session_id"], "stillwrong")
    assert retry_result["next_item"].get("is_scaffolded") is not True


def test_guided_same_word_success_only_counts_as_repaired_after_independent_exit_check():
    db, user = make_session()
    service = PhonicsService(db)
    session = service.start_session(user.id, "adaptive", 1)

    wrong = service.submit_answer(user.id, session["session_id"], "wrong")
    guided = wrong["next_item"]
    after_guidance = service.submit_answer(
        user.id,
        session["session_id"],
        guided["expected_answer"],
    )
    exit_check = after_guidance["next_item"]

    assert exit_check["repair_phase"] == "independent_check"
    assert exit_check["word"] != session["current_item"]["word"]
    completed = service.submit_answer(
        user.id,
        session["session_id"],
        exit_check["expected_answer"],
    )

    assert completed["session_completed"] is True
    assert completed["summary"]["repair_attempted"] == 1
    assert completed["summary"]["repair_checks_completed"] == 1
    assert completed["summary"]["repaired_errors"] == 1
    assert completed["summary"]["unresolved_errors"] == 0
    assert completed["summary"]["independent_items"] == 2
    assert completed["summary"]["independent_correct_answers"] == 1
    assert completed["summary"]["independent_accuracy_rate"] == 50.0
    assert completed["summary"]["repair_details"] == [{
        "source_words": [session["current_item"]["word"]],
        "check_word": exit_check["word"],
        "status": "passed",
    }]


def test_failed_or_hinted_exit_check_stays_unresolved_without_recursive_retry():
    for answer, used_hint in (("stillwrong", False), (None, True)):
        db, user = make_session()
        service = PhonicsService(db)
        session = service.start_session(user.id, "adaptive", 1)
        wrong = service.submit_answer(user.id, session["session_id"], "wrong")
        guided = wrong["next_item"]
        after_guidance = service.submit_answer(
            user.id,
            session["session_id"],
            guided["expected_answer"],
        )
        exit_check = after_guidance["next_item"]
        check_answer = answer or exit_check["expected_answer"]

        completed = service.submit_answer(
            user.id,
            session["session_id"],
            check_answer,
            used_hint=used_hint,
        )

        assert completed["session_completed"] is True
        assert completed["summary"]["repair_attempted"] == 1
        assert completed["summary"]["repair_checks_completed"] == 1
        assert completed["summary"]["repaired_errors"] == 0
        assert completed["summary"]["unresolved_errors"] == 1
        assert completed["summary"]["repair_details"][0]["status"] == "needs_review"
        row = db.query(PhonicsStudySession).filter(
            PhonicsStudySession.session_id == session["session_id"]
        ).one()
        assert len(json.loads(row.items_json)) == 3


def test_repeated_errors_in_the_same_skill_share_one_bounded_exit_check():
    db, user = make_session()
    service = PhonicsService(db)
    session = service.start_session(user.id, "adaptive", 1)
    row = db.query(PhonicsStudySession).filter(
        PhonicsStudySession.session_id == session["session_id"]
    ).one()
    original = session["current_item"]
    row.items_json = json.dumps([original, json.loads(json.dumps(original))], ensure_ascii=False)
    db.commit()

    first_wrong = service.submit_answer(user.id, session["session_id"], "wrong")
    service.submit_answer(
        user.id,
        session["session_id"],
        first_wrong["next_item"]["expected_answer"],
    )
    second_wrong = service.submit_answer(user.id, session["session_id"], "wrong-again")

    items = service.get_active_session_items(session["session_id"])
    assert second_wrong["next_item"]["repair_phase"] == "guided"
    assert sum(item.get("repair_phase") == "independent_check" for item in items) == 1
    assert len(items) == 5


def test_dashboard_exposes_child_mission_and_actionable_parent_week():
    db, user = make_session()
    service = PhonicsService(db)
    session = service.start_session(user.id, "adaptive", 1)
    service.submit_answer(user.id, session["session_id"], session["current_item"]["expected_answer"])

    dashboard = service.get_dashboard(user.id)

    assert dashboard["today_mission"]["title"]
    assert dashboard["today_mission"]["steps"]
    assert dashboard["weekly_report"]["learning_days"] == 1
    assert dashboard["weekly_report"]["can_do"]
    assert dashboard["weekly_report"]["home_activity"]


def test_review_interval_treats_guided_slow_work_as_needing_earlier_recall():
    db, user = make_session()
    service = PhonicsService(db)
    guided = service.start_session(user.id, "adaptive", 1)
    item = guided["current_item"]

    service.submit_answer(
        user.id,
        guided["session_id"],
        item["expected_answer"],
        response_time=40,
        used_hint=True,
    )
    progress = db.query(PhonicsProgress).filter(PhonicsProgress.word_id == item["word_id"]).one()

    assert progress.needs_practice is True
    assert progress.next_review <= progress.last_studied + timedelta(days=1)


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


def test_teacher_session_reference_reads_do_not_grow_with_decoding_item_count():
    counts = {}
    for target_count in (2, 6):
        db, user = make_session()
        service = PhonicsService(db)
        service.ensure_seed_data()
        _, statements = run_with_sql_capture(
            db,
            lambda: service.start_session(user.id, "teacher", target_count),
        )
        counts[target_count] = phonics_reference_read_counts(statements)
        db.close()

    assert counts[2] == counts[6]
    assert counts[6]["rules"] <= 5
    assert counts[6]["words"] <= 4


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


def test_one_interleaved_lesson_does_not_overclaim_retention():
    db, user = make_session()
    service = PhonicsService(db)
    session = service.start_session(user.id, "teacher", 6)

    for item in service.get_active_session_items(session["session_id"]):
        service.submit_answer(user.id, session["session_id"], item["expected_answer"], used_hint=False)

    first_rule = service.get_skill_evidence(user.id)["rules"][0]
    assert first_rule["is_secure"] is False
    assert first_rule["certification_stage"] == "independent_practice"


def test_teacher_plan_advances_past_a_same_day_retention_wait():
    db, user = make_session()
    service = PhonicsService(db)
    session = service.start_session(user.id, "teacher", 6)
    first_rule_id = next(
        item["rule_id"]
        for item in service.get_active_session_items(session["session_id"])
        if item["practice_kind"] == "focus"
    )
    for item in service.get_active_session_items(session["session_id"]):
        service.submit_answer(user.id, session["session_id"], item["expected_answer"], used_hint=False)
    second = service.start_session(user.id, "teacher", 6)
    for item in service.get_active_session_items(second["session_id"]):
        service.submit_answer(user.id, second["session_id"], item["expected_answer"], used_hint=False)

    plan = service.get_learning_path(user.id)["teacher_plan"]

    assert plan["rule_id"] != first_rule_id
    assert plan["plan_stage"] == "independent_practice"
    assert "学习新规则" in plan["next_action"]


def test_teacher_plan_prioritizes_retention_once_it_is_due_on_a_later_day():
    db, user = make_session()
    service = PhonicsService(db)
    session = service.start_session(user.id, "teacher", 6)
    first_rule_id = next(
        item["rule_id"]
        for item in service.get_active_session_items(session["session_id"])
        if item["practice_kind"] == "focus"
    )
    for item in service.get_active_session_items(session["session_id"]):
        service.submit_answer(user.id, session["session_id"], item["expected_answer"], used_hint=False)
    second = service.start_session(user.id, "teacher", 6)
    for item in service.get_active_session_items(second["session_id"]):
        service.submit_answer(user.id, second["session_id"], item["expected_answer"], used_hint=False)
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

    assert session["total_items"] == 3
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


def test_starting_a_session_replaces_the_prior_active_session():
    db, user = make_session()
    service = PhonicsService(db)

    first = service.start_session(user.id, "adaptive", 1)
    second = service.start_session(user.id, "adaptive", 1)
    rows = (
        db.query(PhonicsStudySession)
        .filter(PhonicsStudySession.user_id == user.id)
        .order_by(PhonicsStudySession.id)
        .all()
    )

    assert [row.session_id for row in rows] == [
        first["session_id"],
        second["session_id"],
    ]
    assert [row.status for row in rows] == ["abandoned", "active"]


def test_recovered_legacy_session_is_upgraded_with_decoding_choices():
    db, user = make_session()
    service = PhonicsService(db)
    started = service.start_session(user.id, "teacher", 6)
    row = db.query(PhonicsStudySession).filter(
        PhonicsStudySession.session_id == started["session_id"]
    ).one()
    items = json.loads(row.items_json)
    for item in items:
        item.pop("answer_choices", None)
    row.items_json = json.dumps(items, ensure_ascii=False)
    db.commit()

    recovered, statements = run_with_sql_capture(
        db,
        lambda: PhonicsService(db).get_current_session(user.id),
    )

    assert len(recovered["current_item"]["answer_choices"]) == 3
    persisted = json.loads(row.items_json)
    decoding_items = [item for item in persisted if item["prompt_type"] == "decoding"]
    assert len(decoding_items) == 3
    assert all(len(item["answer_choices"]) == 3 for item in decoding_items)
    assert phonics_reference_read_counts(statements) == {"rules": 1, "words": 2}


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

    for item in service.get_active_session_items(started["session_id"]):
        service.submit_answer(user.id, started["session_id"], item["expected_answer"])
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


def test_pronunciation_summary_uses_two_bounded_queries():
    db, user = make_session()
    user_id = user.id
    service = PhonicsService(db)
    service.record_pronunciation_attempt(user_id, "pat", "pat", True)

    summary, statements = run_with_sql_capture(
        db,
        lambda: service.get_pronunciation_summary(user_id),
    )

    assert summary["total_attempts"] == 1
    assert summary["recognized_attempts"] == 1
    assert len([
        statement
        for statement in statements
        if statement.startswith("select")
    ]) == 2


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


def test_current_session_schema_check_runs_once_per_database(tmp_path, monkeypatch):
    engine = create_engine(
        f"sqlite:///{tmp_path / 'schema-cache.db'}",
        connect_args={"check_same_thread": False},
    )
    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )
    User.__table__.create(bind=engine)
    db = TestingSessionLocal()
    user = User(
        username="schema-cache-learner",
        email="schema-cache-learner@example.com",
        password_hash="not-used",
        full_name="Schema Cache Learner",
        age=8,
    )
    db.add(user)
    db.commit()
    user_id = user.id
    create_calls = []
    original_create_all = Base.metadata.create_all

    def record_create_all(*args, **kwargs):
        create_calls.append(1)
        return original_create_all(*args, **kwargs)

    monkeypatch.setattr(Base.metadata, "create_all", record_create_all)

    service = PhonicsService(db)
    assert service.get_current_session(user_id) is None
    assert service.get_current_session(user_id) is None
    assert create_calls == [1]


def test_pronunciation_attempt_rejects_words_outside_the_course():
    db, user = make_session()
    service = PhonicsService(db)

    with pytest.raises(ValueError, match="课程中没有这个练习词"):
        service.record_pronunciation_attempt(user.id, "notaword", "notaword", True)
