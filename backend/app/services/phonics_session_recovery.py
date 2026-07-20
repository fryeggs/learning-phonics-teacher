# -*- coding: utf-8 -*-
"""Active phonics-session recovery and compatibility reads."""

from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from ..models.database import ensure_tables
from .phonics_analysis import PhonicsWordAnalyzer
from .phonics_lesson_builder import PhonicsLessonBuilder
from .phonics_session_repository import PhonicsSessionRepository


class PhonicsSessionRecoveryService:
    """Restore active lessons and upgrade legacy persisted lesson items."""

    def __init__(self, db: Session, word_analyzer: PhonicsWordAnalyzer):
        self.db = db
        self.word_analyzer = word_analyzer
        self.sessions = PhonicsSessionRepository(db)

    def current(self, user_id: int) -> Optional[Dict[str, Any]]:
        ensure_tables(self.db.get_bind())
        row = self.sessions.latest_active(user_id)
        if not row:
            return None

        items = self.sessions.items(row)
        if PhonicsLessonBuilder.needs_decoding_choice_upgrade(items):
            upgraded = PhonicsLessonBuilder(
                self.db,
                self.word_analyzer,
            ).upgrade_missing_decoding_choices(items)
            if upgraded:
                self.sessions.store_items(row, items)
                self.db.commit()

        return {
            "session_id": row.session_id,
            "session_type": row.session_type,
            "total_items": len(items),
            "current_item": items[row.current_index],
            "teacher_message": "已恢复上次练习。继续按“找字母组合、说声音、连读”的顺序完成。",
            "progress": {
                "current": row.current_index + 1,
                "total": len(items),
                "correct": row.correct_count,
                "percentage": round(row.current_index / len(items) * 100, 1),
            },
        }

    def active_items(self, session_id: str) -> List[Dict[str, Any]]:
        row = self.sessions.active_by_id(session_id)
        if not row:
            raise ValueError("Session not found")
        return self.sessions.items(row)
