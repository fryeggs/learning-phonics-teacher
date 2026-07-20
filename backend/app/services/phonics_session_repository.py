# -*- coding: utf-8 -*-
"""Persistence boundary for active phonics study sessions."""

from datetime import datetime
import json
from typing import Any, Dict, List, Optional

from sqlalchemy import and_
from sqlalchemy.orm import Session

from ..models.phonics import PhonicsStudySession


class PhonicsSessionRepository:
    """Query and stage session rows without owning transaction commits."""

    def __init__(self, db: Session):
        self.db = db

    def active_for_submission(
        self,
        user_id: int,
        session_id: str,
    ) -> Optional[PhonicsStudySession]:
        return (
            self.db.query(PhonicsStudySession)
            .filter(
                and_(
                    PhonicsStudySession.session_id == session_id,
                    PhonicsStudySession.user_id == user_id,
                    PhonicsStudySession.status == "active",
                )
            )
            .first()
        )

    def latest_active(self, user_id: int) -> Optional[PhonicsStudySession]:
        return (
            self.db.query(PhonicsStudySession)
            .filter(
                and_(
                    PhonicsStudySession.user_id == user_id,
                    PhonicsStudySession.status == "active",
                )
            )
            .order_by(
                PhonicsStudySession.started_at.desc(),
                PhonicsStudySession.id.desc(),
            )
            .first()
        )

    def active_by_id(self, session_id: str) -> Optional[PhonicsStudySession]:
        return (
            self.db.query(PhonicsStudySession)
            .filter(
                and_(
                    PhonicsStudySession.session_id == session_id,
                    PhonicsStudySession.status == "active",
                )
            )
            .first()
        )

    def stage_replacement(
        self,
        user_id: int,
        session_id: str,
        session_type: str,
        items: List[Dict[str, Any]],
    ) -> PhonicsStudySession:
        """Abandon prior work and stage one new active row for one commit."""

        self.db.query(PhonicsStudySession).filter(
            and_(
                PhonicsStudySession.user_id == user_id,
                PhonicsStudySession.status == "active",
            )
        ).update({"status": "abandoned"}, synchronize_session=False)
        row = PhonicsStudySession(
            session_id=session_id,
            user_id=user_id,
            session_type=session_type,
            items_json=json.dumps(items, ensure_ascii=False),
            answers_json="[]",
            current_index=0,
            correct_count=0,
            status="active",
            started_at=datetime.now(),
        )
        self.db.add(row)
        return row

    @staticmethod
    def items(row: PhonicsStudySession) -> List[Dict[str, Any]]:
        return json.loads(row.items_json)

    @staticmethod
    def answers(row: PhonicsStudySession) -> List[Dict[str, Any]]:
        return json.loads(row.answers_json)

    @staticmethod
    def store_items(
        row: PhonicsStudySession,
        items: List[Dict[str, Any]],
    ) -> None:
        row.items_json = json.dumps(items, ensure_ascii=False)

    @staticmethod
    def store_answers(
        row: PhonicsStudySession,
        answers: List[Dict[str, Any]],
    ) -> None:
        row.answers_json = json.dumps(answers, ensure_ascii=False)

    @staticmethod
    def mark_completed(row: PhonicsStudySession) -> None:
        row.status = "completed"
        row.completed_at = datetime.now()
