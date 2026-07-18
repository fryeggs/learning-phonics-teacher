# -*- coding: utf-8 -*-
"""Phonics learning data models."""

from datetime import date, datetime

from sqlalchemy import Boolean, Column, Date, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from ..data.phonics_audio import CREDIT, human_audio_for, human_audio_sequence_for
from ..data.phonics_hints import sound_hint_for
from .database import Base


class PhonicsRule(Base):
    """A grapheme-to-sound rule in the phonics curriculum."""

    __tablename__ = "phonics_rules"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(80), unique=True, nullable=False, index=True)
    unit_slug = Column(String(80), nullable=False, index=True)
    unit_title = Column(String(120), nullable=False)
    lesson_order = Column(Integer, nullable=False, index=True)
    title = Column(String(160), nullable=False)
    grapheme = Column(String(20), nullable=False, index=True)
    phoneme = Column(String(40), nullable=False)
    rule_type = Column(String(40), nullable=False, index=True)
    rule_summary = Column(Text, nullable=False)
    teacher_tip = Column(Text, nullable=False)
    common_mistake = Column(Text, nullable=False)
    level = Column(Integer, default=1, index=True)
    is_active = Column(Boolean, default=True, index=True)

    words = relationship("PhonicsWord", back_populates="rule", cascade="all, delete-orphan")

    def to_dict(self, include_words=False):
        audio = human_audio_for(self.phoneme)
        audio_sequence = human_audio_sequence_for(self.phoneme)
        if self.rule_type == "tricky-word":
            playback_kind = "whole-word"
            audio_urls = []
        elif audio:
            playback_kind = "human-recording"
            audio_urls = [audio.local_url]
        elif audio_sequence:
            playback_kind = "human-sequence"
            audio_urls = [recording.local_url for recording in audio_sequence]
        else:
            playback_kind = "anchor-word"
            audio_urls = []
        data = {
            "id": self.id,
            "slug": self.slug,
            "unit_slug": self.unit_slug,
            "unit_title": self.unit_title,
            "lesson_order": self.lesson_order,
            "title": self.title,
            "grapheme": self.grapheme,
            "phoneme": self.phoneme,
            "sound_hint": sound_hint_for(self.phoneme),
            "rule_type": self.rule_type,
            "rule_summary": self.rule_summary,
            "teacher_tip": self.teacher_tip,
            "common_mistake": self.common_mistake,
            "level": self.level,
            "sound_audio_url": audio.local_url if audio else None,
            "sound_audio_kind": "human-recording" if audio else "anchor-word-only",
            "sound_audio_urls": audio_urls,
            "sound_playback_kind": playback_kind,
            "sound_audio_credit": CREDIT if audio or audio_sequence else None,
            "memory_tip": self._memory_tip(),
        }
        if include_words:
            data["words"] = [word.to_dict() for word in self.words]
        return data

    def _memory_tip(self):
        if self.rule_type == "tricky-word":
            return "这类词有不规则部分：整词听、整词读、整词记。"
        if self.rule_type == "short-vowel":
            return "这个元音要读得短而干脆，不要拖成长音。"
        if self.rule_type in {"long-vowel", "split-digraph"}:
            return "元音在这里读字母本名；把整个结构看成一个发音单位。"
        if self.rule_type in {"vowel-team", "vowel-team-alternative", "r-controlled"}:
            return "几个字母合在一起，只当作一个声音来读。"
        if self.rule_type in {"consonant-digraph", "consonant-trigraph"}:
            return "两个或三个辅音字母合体，只发一个组合音。"
        if self.rule_type in {"silent-letter", "word-ending"}:
            return "先认出整个固定结构，再一次读出它的声音。"
        if self.rule_type.startswith("consonant"):
            return "只发这个辅音本身，声音要短，不要在后面加“呃”。"
        return "先听清这个音，再用代表词确认，最后连续模仿三次。"


class PhonicsWord(Base):
    """A decodable word demonstrating a phonics rule."""

    __tablename__ = "phonics_words"
    __table_args__ = (UniqueConstraint("rule_id", "word", name="uq_phonics_rule_word"),)

    id = Column(Integer, primary_key=True, index=True)
    rule_id = Column(Integer, ForeignKey("phonics_rules.id"), nullable=False, index=True)
    word = Column(String(80), nullable=False, index=True)
    meaning = Column(String(200), nullable=False)
    phoneme_segments = Column(Text, nullable=False)
    grapheme_segments = Column(Text, nullable=False)
    decoding_steps = Column(Text, nullable=False)
    spelling_hint = Column(Text, nullable=False)
    difficulty = Column(Integer, default=1, index=True)
    is_tricky = Column(Boolean, default=False, index=True)

    rule = relationship("PhonicsRule", back_populates="words")

    def to_dict(self):
        phonemes = self.phoneme_segments.split("|")
        spoken = [phoneme.strip("/") for phoneme in phonemes if phoneme and phoneme != "/∅/"]
        return {
            "id": self.id,
            "rule_id": self.rule_id,
            "word": self.word,
            "meaning": self.meaning,
            "phoneme_segments": phonemes,
            "grapheme_segments": self.grapheme_segments.split("|"),
            "decoding_steps": self.decoding_steps.split("|"),
            "spelling_hint": self.spelling_hint,
            "difficulty": self.difficulty,
            "is_tricky": self.is_tricky,
            "word_ipa": f"/{''.join(spoken)}/",
        }


class PhonicsProgress(Base):
    """Per-user mastery for a phonics rule and optional word."""

    __tablename__ = "phonics_progress"
    __table_args__ = (UniqueConstraint("user_id", "rule_id", "word_id", name="uq_phonics_user_rule_word"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    rule_id = Column(Integer, ForeignKey("phonics_rules.id"), nullable=False, index=True)
    word_id = Column(Integer, ForeignKey("phonics_words.id"), nullable=True, index=True)
    correct_count = Column(Integer, default=0)
    total_attempts = Column(Integer, default=0)
    error_count = Column(Integer, default=0)
    mastery_level = Column(String(20), default="new", index=True)
    next_review = Column(DateTime(timezone=True))
    last_studied = Column(DateTime(timezone=True))
    needs_practice = Column(Boolean, default=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    rule = relationship("PhonicsRule")
    word = relationship("PhonicsWord")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "rule_id": self.rule_id,
            "word_id": self.word_id,
            "correct_count": self.correct_count,
            "total_attempts": self.total_attempts,
            "error_count": self.error_count,
            "mastery_level": self.mastery_level,
            "next_review": self.next_review.isoformat() if self.next_review else None,
            "last_studied": self.last_studied.isoformat() if self.last_studied else None,
            "needs_practice": self.needs_practice,
        }


class PhonicsSkillEvidence(Base):
    """Independent evidence for print-to-sound and sound-to-print mastery."""

    __tablename__ = "phonics_skill_evidence"
    __table_args__ = (UniqueConstraint("user_id", "rule_id", "skill_mode", name="uq_phonics_user_rule_mode"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    rule_id = Column(Integer, ForeignKey("phonics_rules.id"), nullable=False, index=True)
    skill_mode = Column(String(20), nullable=False, index=True)
    correct_count = Column(Integer, default=0)
    total_attempts = Column(Integer, default=0)
    error_count = Column(Integer, default=0)
    last_practiced = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    rule = relationship("PhonicsRule")


class PhonicsCertificationEvidence(Base):
    """Evidence required before the UI may claim a rule is mastered."""

    __tablename__ = "phonics_certification_evidence"
    __table_args__ = (UniqueConstraint("user_id", "rule_id", "skill_mode", name="uq_phonics_cert_user_rule_mode"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    rule_id = Column(Integer, ForeignKey("phonics_rules.id"), nullable=False, index=True)
    skill_mode = Column(String(20), nullable=False, index=True)
    independent_correct = Column(Integer, default=0)
    distinct_word_ids = Column(Text, default="")
    first_independent_date = Column(Date)
    retention_confirmed = Column(Boolean, default=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class PhonicsDailyActivity(Base):
    """One aggregate row per learner and study day."""

    __tablename__ = "phonics_daily_activity"
    __table_args__ = (UniqueConstraint("user_id", "activity_date", name="uq_phonics_user_activity_date"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    activity_date = Column(Date, nullable=False, default=date.today, index=True)
    attempts = Column(Integer, default=0)
    correct_answers = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class PhonicsIntroductionProgress(Base):
    """Guided sound exposure that never counts as mastery evidence."""

    __tablename__ = "phonics_introduction_progress"
    __table_args__ = (UniqueConstraint("user_id", "rule_id", name="uq_phonics_intro_user_rule"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    rule_id = Column(Integer, ForeignKey("phonics_rules.id"), nullable=False, index=True)
    heard_count = Column(Integer, nullable=False, default=0)
    repetition_count = Column(Integer, nullable=False, default=0)
    completed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class PhonicsStudySession(Base):
    """Persisted snapshot of an in-progress teacher session."""

    __tablename__ = "phonics_study_sessions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(36), unique=True, nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    session_type = Column(String(24), nullable=False, index=True)
    items_json = Column(Text, nullable=False)
    answers_json = Column(Text, nullable=False, default="[]")
    current_index = Column(Integer, nullable=False, default=0)
    correct_count = Column(Integer, nullable=False, default=0)
    status = Column(String(20), nullable=False, default="active", index=True)
    started_at = Column(DateTime(timezone=True), nullable=False, default=datetime.now)
    completed_at = Column(DateTime(timezone=True))
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class PhonicsPronunciationAttempt(Base):
    """Browser speech-recognition evidence, separate from mastery."""

    __tablename__ = "phonics_pronunciation_attempts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    target_word = Column(String(80), nullable=False, index=True)
    transcript = Column(String(200), nullable=False, default="")
    is_recognized = Column(Boolean, nullable=False, default=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
