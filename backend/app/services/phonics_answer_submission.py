# -*- coding: utf-8 -*-
"""Complete answer-submission command for an active phonics session."""

from typing import Any, Dict, Optional

from sqlalchemy.orm import Session

from .phonics_analysis import PhonicsWordAnalyzer
from .phonics_lesson_builder import PhonicsLessonBuilder
from .phonics_progress import PhonicsProgressReader
from .phonics_progress_writer import PhonicsProgressWriter
from .phonics_session_evaluator import PhonicsSessionEvaluator
from .phonics_session_repository import PhonicsSessionRepository


class PhonicsAnswerSubmissionService:
    """Score, record, repair, and advance one active-session answer."""

    def __init__(
        self,
        db: Session,
        progress_reader: PhonicsProgressReader,
        word_analyzer: PhonicsWordAnalyzer,
    ):
        self.db = db
        self.progress_reader = progress_reader
        self.lesson_builder = PhonicsLessonBuilder(db, word_analyzer)
        self.progress_writer = PhonicsProgressWriter(db)
        self.sessions = PhonicsSessionRepository(db)

    def submit(
        self,
        user_id: int,
        session_id: str,
        answer: str,
        response_time: Optional[float] = None,
        used_hint: bool = False,
    ) -> Dict[str, Any]:
        row = self.sessions.active_for_submission(user_id, session_id)
        if not row:
            raise ValueError("Session not found")

        items = self.sessions.items(row)
        answers = self.sessions.answers(row)
        item = items[row.current_index]
        normalized = self.lesson_builder.normalize_answer(
            answer,
            item["prompt_type"],
        )
        expected = self.lesson_builder.normalize_answer(
            item["expected_answer"],
            item["prompt_type"],
        )
        is_correct = normalized == expected
        effective_hint = bool(used_hint or item.get("used_hint_required"))
        is_comprehension = item["prompt_type"] == "comprehension"
        self.progress_writer.record_attempt(
            user_id,
            item,
            is_correct,
            effective_hint,
            response_time,
        )
        feedback = (
            self.lesson_builder.story_feedback(item, is_correct)
            if is_comprehension
            else self.lesson_builder.feedback(item, answer, is_correct)
        )
        repair_phase = item.get("repair_phase")
        starts_repair = (
            not is_correct
            and not is_comprehension
            and not item.get("is_scaffolded")
            and repair_phase != "independent_check"
        )
        repair_id = item.get("repair_id") or (
            f"{item['rule_id']}:{item['prompt_type']}" if starts_repair else None
        )
        answer_record = {
            "word": item["word"],
            "answer": answer,
            "is_correct": is_correct,
            "prompt_type": item["prompt_type"],
            "error_category": feedback["category"],
            "used_hint": effective_hint,
            "response_time": response_time,
        }
        if repair_id:
            answer_record.update(
                {
                    "repair_id": repair_id,
                    "repair_phase": (
                        "source_error" if starts_repair else repair_phase
                    ),
                }
            )
        answers.append(answer_record)
        PhonicsSessionEvaluator.adjust_independent_check_feedback(
            repair_phase,
            is_correct,
            effective_hint,
            feedback,
        )

        if starts_repair and repair_id:
            PhonicsSessionEvaluator(
                self.db,
                self.progress_reader,
            ).apply_repair(
                item,
                items,
                row.current_index,
                repair_id,
                feedback,
                self.lesson_builder,
            )
            self.sessions.store_items(row, items)

        if is_correct:
            row.correct_count += 1
        row.current_index += 1
        self.sessions.store_answers(row, answers)
        if row.current_index >= len(items):
            summary = PhonicsSessionEvaluator.build_summary(
                items,
                answers,
                row.correct_count,
                feedback,
            )
            self.sessions.mark_completed(row)
            self.db.commit()
            return {
                "session_completed": True,
                "is_correct": is_correct,
                "feedback": feedback,
                "summary": summary,
            }

        self.db.commit()
        return {
            "session_completed": False,
            "is_correct": is_correct,
            "feedback": feedback,
            "next_item": items[row.current_index],
            "progress": {
                "current": row.current_index + 1,
                "total": len(items),
                "correct": row.correct_count,
                "percentage": round(row.current_index / len(items) * 100, 1),
            },
        }
