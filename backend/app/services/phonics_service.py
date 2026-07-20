# -*- coding: utf-8 -*-
"""Teacher-guided phonics curriculum and study service."""

from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from .phonics_analysis import PhonicsWordAnalyzer
from .phonics_answer_submission import PhonicsAnswerSubmissionService
from .phonics_curriculum import PhonicsCurriculumCatalog
from .phonics_dashboard import PhonicsDashboardProjector
from .phonics_foundation import PhonicsFoundationService
from .phonics_progress import PhonicsProgressReader
from .phonics_pronunciation import PhonicsPronunciationService
from .phonics_session_recovery import PhonicsSessionRecoveryService
from .phonics_session_starter import PhonicsSessionStarter


class PhonicsService:
    """Service for curriculum, sessions, teacher feedback, and progress."""

    def __init__(self, db: Session):
        self.db = db
        self.word_analyzer = PhonicsWordAnalyzer(db)
        self.progress_reader = PhonicsProgressReader(db)

    def ensure_seed_data(self, force: bool = False) -> None:
        PhonicsCurriculumCatalog(self.db).ensure_seed_data(force)

    def get_curriculum(self) -> List[Dict[str, Any]]:
        return PhonicsCurriculumCatalog(self.db).get_curriculum()

    def search(self, query: str) -> List[Dict[str, Any]]:
        return PhonicsCurriculumCatalog(self.db).search(query)

    def analyze_word(self, word: str) -> Dict[str, Any]:
        self.ensure_seed_data()
        return self.word_analyzer.analyze(word)

    def start_session(
        self,
        user_id: int,
        session_type: str = "adaptive",
        target_count: int = 10,
        learner_stage: str = "auto",
        self_report: Optional[str] = None,
    ) -> Dict[str, Any]:
        self.ensure_seed_data()
        return PhonicsSessionStarter(
            self.db,
            self.progress_reader,
            self.word_analyzer,
        ).start(
            user_id,
            session_type,
            target_count,
            learner_stage,
            self_report,
        )

    def submit_answer(
        self,
        user_id: int,
        session_id: str,
        answer: str,
        response_time: Optional[float] = None,
        used_hint: bool = False,
    ) -> Dict[str, Any]:
        return PhonicsAnswerSubmissionService(
            self.db,
            self.progress_reader,
            self.word_analyzer,
        ).submit(
            user_id,
            session_id,
            answer,
            response_time,
            used_hint,
        )

    def get_current_session(self, user_id: int) -> Optional[Dict[str, Any]]:
        return PhonicsSessionRecoveryService(
            self.db,
            self.word_analyzer,
        ).current(user_id)

    def record_pronunciation_attempt(self, user_id: int, target_word: str, transcript: str, is_recognized: bool) -> Dict[str, Any]:
        self.ensure_seed_data()
        return PhonicsPronunciationService(self.db).record_attempt(
            user_id=user_id,
            target_word=target_word,
            transcript=transcript,
            is_recognized=is_recognized,
        )

    def get_pronunciation_summary(self, user_id: int) -> Dict[str, Any]:
        return PhonicsPronunciationService(self.db).summary(user_id)

    def get_dashboard(self, user_id: int, daily_goal: int = 10) -> Dict[str, Any]:
        self.ensure_seed_data()
        return PhonicsDashboardProjector(
            self.db,
            self.progress_reader,
        ).dashboard(user_id, daily_goal)

    def get_progress(self, user_id: int) -> Dict[str, Any]:
        curriculum_units = self.get_curriculum()
        return PhonicsDashboardProjector(
            self.db,
            self.progress_reader,
        ).progress(user_id, curriculum_units)

    def get_skill_evidence(self, user_id: int) -> Dict[str, Any]:
        self.ensure_seed_data()
        return self.progress_reader.skill_evidence(user_id)

    def get_learning_path(self, user_id: int) -> Dict[str, Any]:
        self.ensure_seed_data()
        return self.progress_reader.learning_path(user_id)

    def get_foundation_status(self, user_id: int) -> Dict[str, Any]:
        self.ensure_seed_data()
        return PhonicsFoundationService(self.db).get_status(user_id)

    def complete_foundation_sound(
        self,
        user_id: int,
        rule_id: int,
        heard_count: int,
        repetition_count: int,
        blend_completed: bool = False,
    ) -> Dict[str, Any]:
        return PhonicsFoundationService(self.db).complete(
            user_id,
            rule_id,
            heard_count,
            repetition_count,
            blend_completed,
        )

    def get_active_session_items(self, session_id: str) -> List[Dict[str, Any]]:
        return PhonicsSessionRecoveryService(
            self.db,
            self.word_analyzer,
        ).active_items(session_id)
