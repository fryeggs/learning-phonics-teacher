# -*- coding: utf-8 -*-
"""Create and persist one phonics study session."""

from typing import Any, Dict, Optional
import uuid

from sqlalchemy.orm import Session

from .phonics_analysis import PhonicsWordAnalyzer
from .phonics_lesson_builder import PhonicsLessonBuilder
from .phonics_progress import PhonicsProgressReader
from .phonics_session_repository import PhonicsSessionRepository
from .phonics_word_selector import PhonicsWordSelector


class PhonicsSessionStarter:
    """Select, project, and persist one complete lesson start command."""

    def __init__(
        self,
        db: Session,
        progress_reader: PhonicsProgressReader,
        word_analyzer: PhonicsWordAnalyzer,
    ):
        self.db = db
        self.word_selector = PhonicsWordSelector(db, progress_reader)
        self.lesson_builder = PhonicsLessonBuilder(db, word_analyzer)
        self.sessions = PhonicsSessionRepository(db)

    def start(
        self,
        user_id: int,
        session_type: str = "adaptive",
        target_count: int = 10,
        learner_stage: str = "auto",
        self_report: Optional[str] = None,
    ) -> Dict[str, Any]:
        if session_type == "diagnostic":
            words = self.word_selector.select_diagnostic_words(
                target_count,
                learner_stage,
            )
            selections = [(word, "diagnostic") for word in words]
        elif session_type == "teacher":
            selections = self.word_selector.select_teacher_words(
                user_id,
                target_count,
            )
            words = [word for word, _ in selections]
        else:
            words = self.word_selector.select_words(
                user_id,
                session_type,
                target_count,
            )
            selections = [
                (word, "recall" if session_type == "review" else "practice")
                for word in words
            ]
        if not words:
            raise ValueError("No phonics words available")

        self.lesson_builder.prepare(
            words,
            include_decoding_choices=session_type in {"diagnostic", "teacher"},
        )
        items = []
        for index, (word, practice_kind) in enumerate(selections):
            prompt_type = (
                "decoding"
                if session_type in {"diagnostic", "teacher"} and index % 2 == 0
                else "encoding"
            )
            lesson_stage = self.lesson_builder.lesson_stage(index, practice_kind)
            items.append(
                self.lesson_builder.build_item(
                    word,
                    prompt_type,
                    practice_kind,
                    lesson_stage,
                )
            )
        if session_type == "teacher":
            focus_word = next(
                (word for word, kind in selections if kind == "focus"),
                words[0],
            )
            items.append(
                self.lesson_builder.build_story_item(
                    self.lesson_builder.rule_for_word(focus_word)
                )
            )

        session_id = str(uuid.uuid4())
        mode_counts = {
            mode: sum(item["prompt_type"] == mode for item in items)
            for mode in ("decoding", "encoding")
        }
        sampled_units = list(
            dict.fromkeys(
                self.lesson_builder.rule_for_word(word).unit_slug
                for word in words
            )
        )
        self.sessions.stage_replacement(
            user_id,
            session_id,
            session_type,
            items,
        )
        self.db.commit()

        return {
            "session_id": session_id,
            "session_type": session_type,
            "total_items": len(items),
            "current_item": items[0],
            "teacher_message": "今天只做四件事：复习、拼词、读故事、说意思。",
            "progress": {
                "current": 1,
                "total": len(items),
                "correct": 0,
                "percentage": 0,
            },
            "mode_counts": mode_counts,
            "sampled_units": sampled_units,
            "estimated_minutes": (
                8
                if session_type == "teacher"
                else max(3, round(len(items) * 0.7))
            ),
            "diagnostic_profile": {
                "learner_stage": learner_stage,
                "self_report": self_report,
            }
            if session_type == "diagnostic"
            else None,
        }
