"""Write-side phonics practice evidence and review scheduling."""

from datetime import date, datetime, timedelta
from typing import Any, Dict, Optional

from sqlalchemy import and_
from sqlalchemy.orm import Session

from ..models.phonics import (
    PhonicsCertificationEvidence,
    PhonicsDailyActivity,
    PhonicsProgress,
    PhonicsSkillEvidence,
)
from .phonics_progress import parse_word_id_set


class PhonicsProgressWriter:
    """Persist one answer's progress, certification, and daily activity records."""

    def __init__(self, db: Session):
        self.db = db

    def record_attempt(
        self,
        user_id: int,
        item: Dict[str, Any],
        is_correct: bool,
        used_hint: bool,
        response_time: Optional[float],
    ) -> None:
        """Persist one complete answer while preserving established commits."""

        if item["prompt_type"] != "comprehension":
            self.update_progress(
                user_id,
                item["rule_id"],
                item["word_id"],
                is_correct,
                used_hint=used_hint,
                response_time=response_time,
            )
            self.record_skill_evidence(
                user_id,
                item["rule_id"],
                item["word_id"],
                item["prompt_type"],
                is_correct,
                used_hint,
            )
        self.record_daily_activity(user_id, is_correct)

    def record_skill_evidence(
        self,
        user_id: int,
        rule_id: int,
        word_id: int,
        skill_mode: str,
        is_correct: bool,
        used_hint: bool,
    ) -> None:
        row = self.db.query(PhonicsSkillEvidence).filter(
            and_(
                PhonicsSkillEvidence.user_id == user_id,
                PhonicsSkillEvidence.rule_id == rule_id,
                PhonicsSkillEvidence.skill_mode == skill_mode,
            )
        ).first()
        if not row:
            row = PhonicsSkillEvidence(
                user_id=user_id,
                rule_id=rule_id,
                skill_mode=skill_mode,
                correct_count=0,
                total_attempts=0,
                error_count=0,
            )
            self.db.add(row)
        row.total_attempts += 1
        row.correct_count += int(is_correct)
        row.error_count += int(not is_correct)
        row.last_practiced = datetime.now()

        certification = self.db.query(PhonicsCertificationEvidence).filter(
            and_(
                PhonicsCertificationEvidence.user_id == user_id,
                PhonicsCertificationEvidence.rule_id == rule_id,
                PhonicsCertificationEvidence.skill_mode == skill_mode,
            )
        ).first()
        if not certification:
            certification = PhonicsCertificationEvidence(
                user_id=user_id,
                rule_id=rule_id,
                skill_mode=skill_mode,
                independent_correct=0,
                distinct_word_ids="",
                retention_confirmed=False,
            )
            self.db.add(certification)
        if is_correct and not used_hint:
            certification.independent_correct += 1
            word_ids = parse_word_id_set(certification.distinct_word_ids)
            word_ids.add(word_id)
            certification.distinct_word_ids = ",".join(str(value) for value in sorted(word_ids))
            if certification.first_independent_date and certification.first_independent_date < date.today():
                certification.retention_confirmed = True
            elif not certification.first_independent_date:
                certification.first_independent_date = date.today()
        self.db.commit()

    def update_progress(
        self,
        user_id: int,
        rule_id: int,
        word_id: int,
        is_correct: bool,
        used_hint: bool = False,
        response_time: Optional[float] = None,
    ) -> None:
        row = (
            self.db.query(PhonicsProgress)
            .filter(
                and_(
                    PhonicsProgress.user_id == user_id,
                    PhonicsProgress.rule_id == rule_id,
                    PhonicsProgress.word_id == word_id,
                )
            )
            .first()
        )
        if not row:
            row = PhonicsProgress(
                user_id=user_id,
                rule_id=rule_id,
                word_id=word_id,
                correct_count=0,
                total_attempts=0,
                error_count=0,
                mastery_level="new",
                needs_practice=False,
            )
            self.db.add(row)
        row.total_attempts += 1
        row.last_studied = datetime.now()
        if is_correct:
            row.correct_count += 1
            row.mastery_level = "mastered" if row.correct_count >= 2 else "learning"
            if used_hint:
                row.needs_practice = True
                row.next_review = datetime.now() + timedelta(hours=12)
            else:
                row.needs_practice = False
                strength = max(0, row.correct_count - row.error_count - 1)
                interval_days = [1, 3, 7, 14, 30][min(strength, 4)]
                if response_time is not None and response_time > 25:
                    interval_days = max(0.5, interval_days / 2)
                row.next_review = datetime.now() + timedelta(days=interval_days)
        else:
            row.error_count += 1
            row.needs_practice = True
            row.mastery_level = "reviewing"
            row.next_review = datetime.now() + timedelta(hours=4)
        self.db.commit()

    def record_daily_activity(self, user_id: int, is_correct: bool) -> None:
        activity = (
            self.db.query(PhonicsDailyActivity)
            .filter(
                and_(
                    PhonicsDailyActivity.user_id == user_id,
                    PhonicsDailyActivity.activity_date == date.today(),
                )
            )
            .first()
        )
        if not activity:
            activity = PhonicsDailyActivity(
                user_id=user_id,
                activity_date=date.today(),
                attempts=0,
                correct_answers=0,
            )
            self.db.add(activity)
        activity.attempts += 1
        if is_correct:
            activity.correct_answers += 1
        self.db.commit()
