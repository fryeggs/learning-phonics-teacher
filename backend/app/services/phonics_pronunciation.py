# -*- coding: utf-8 -*-
"""Persist and project learner pronunciation practice."""

from typing import Any, Dict

from sqlalchemy import case, func
from sqlalchemy.orm import Session

from ..models.phonics import PhonicsPronunciationAttempt, PhonicsWord


class PhonicsPronunciationService:
    """Own pronunciation-attempt validation, writes, and summaries."""

    def __init__(self, db: Session):
        self.db = db

    def record_attempt(
        self,
        user_id: int,
        target_word: str,
        transcript: str,
        is_recognized: bool,
    ) -> Dict[str, Any]:
        normalized_target = (target_word or "").strip().lower()
        exists = (
            self.db.query(PhonicsWord.id)
            .filter(func.lower(PhonicsWord.word) == normalized_target)
            .first()
        )
        if not exists:
            raise ValueError("课程中没有这个练习词")
        self.db.add(
            PhonicsPronunciationAttempt(
                user_id=user_id,
                target_word=normalized_target,
                transcript=(transcript or "").strip().lower(),
                is_recognized=bool(is_recognized),
            )
        )
        self.db.commit()
        return self.summary(user_id)

    def summary(self, user_id: int) -> Dict[str, Any]:
        total, recognized = (
            self.db.query(
                func.count(PhonicsPronunciationAttempt.id),
                func.coalesce(
                    func.sum(
                        case(
                            (PhonicsPronunciationAttempt.is_recognized == True, 1),
                            else_=0,
                        )
                    ),
                    0,
                ),
            )
            .filter(PhonicsPronunciationAttempt.user_id == user_id)
            .one()
        )
        latest = (
            self.db.query(PhonicsPronunciationAttempt)
            .filter(PhonicsPronunciationAttempt.user_id == user_id)
            .order_by(PhonicsPronunciationAttempt.id.desc())
            .first()
        )
        return {
            "total_attempts": total,
            "recognized_attempts": recognized,
            "latest": {
                "target_word": latest.target_word,
                "transcript": latest.transcript,
                "is_recognized": latest.is_recognized,
                "created_at": (
                    latest.created_at.isoformat() if latest.created_at else None
                ),
            }
            if latest
            else None,
        }
