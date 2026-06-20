from pathlib import Path

from backend.app.models.phonics import PhonicsRule

try:
    from backend.app.data.phonics_audio import HUMAN_AUDIO_BY_PHONEME
except ModuleNotFoundError:
    HUMAN_AUDIO_BY_PHONEME = {}


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def make_rule(slug: str, phoneme: str, rule_type: str = "consonant") -> PhonicsRule:
    return PhonicsRule(
        slug=slug,
        unit_slug="test",
        unit_title="test",
        lesson_order=1,
        title=slug,
        grapheme=slug,
        phoneme=phoneme,
        rule_type=rule_type,
        rule_summary="test",
        teacher_tip="test",
        common_mistake="test",
        level=1,
    )


def test_core_sounds_use_reviewed_human_mp3_assets():
    for slug, phoneme in [
        ("p", "/p/"),
        ("a", "/æ/"),
        ("long-a", "/eɪ/"),
        ("sh", "/ʃ/"),
        ("th-voiced", "/ð/"),
        ("ou", "/aʊ/"),
    ]:
        data = make_rule(slug, phoneme).to_dict()
        assert data["sound_audio_url"].startswith("/audio/phonics/human/")
        assert data["sound_audio_url"].endswith(".mp3")
        assert data["sound_audio_kind"] == "human-recording"
        assert data["sound_audio_credit"] == "Sound City Reading / Kathryn J. Davis"
        assert data["sound_audio_urls"] == [data["sound_audio_url"]]
        assert data["sound_playback_kind"] == "human-recording"


def test_every_mapped_human_recording_is_bundled_and_has_source_metadata():
    assert len(HUMAN_AUDIO_BY_PHONEME) >= 35
    for metadata in HUMAN_AUDIO_BY_PHONEME.values():
        assert metadata.source_url.startswith("https://www.soundcityreading.net/")
        assert metadata.source_page.startswith("https://www.soundcityreading.net/")
        asset = PROJECT_ROOT / "frontend" / "public" / metadata.local_url.lstrip("/")
        assert asset.exists(), metadata.local_url
        assert asset.stat().st_size > 1000, metadata.local_url


def test_reviewed_sound_sequences_return_ordered_human_recordings():
    data = make_rule("nk", "/ŋk/", "consonant-digraph").to_dict()

    assert data["sound_audio_url"] is None
    assert data["sound_audio_kind"] == "anchor-word-only"
    assert data["sound_playback_kind"] == "human-sequence"
    assert data["sound_audio_urls"] == [
        "/audio/phonics/human/ng.mp3",
        "/audio/phonics/human/k.mp3",
    ]
    assert data["sound_audio_credit"] == "Sound City Reading / Kathryn J. Davis"


def test_unreviewed_sound_uses_honest_anchor_word_fallback():
    rule = make_rule("tion", "/ʃən/", "word-ending")
    rule.words = []
    data = rule.to_dict()

    assert data["sound_audio_url"] is None
    assert data["sound_audio_kind"] == "anchor-word-only"
    assert data["sound_playback_kind"] == "anchor-word"
    assert data["sound_audio_urls"] == []
    assert data["sound_audio_credit"] is None


def test_tricky_word_transcription_is_not_presented_as_a_phoneme():
    data = make_rule("said", "/sɛd/", "tricky-word").to_dict()

    assert data["sound_audio_url"] is None
    assert data["sound_audio_urls"] == []
    assert data["sound_playback_kind"] == "whole-word"


def test_legacy_generator_cannot_regenerate_apple_synthesized_phonemes():
    source = (PROJECT_ROOT / "scripts" / "generate_phonics_audio.py").read_text()
    assert "APPLE_PHONEMES" not in source
    assert '"say"' not in source
    assert "sync_human_phonics_audio" in source
