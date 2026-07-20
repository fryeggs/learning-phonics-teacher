# -*- coding: utf-8 -*-
"""Repair checks and completion summaries for phonics study sessions."""

import copy
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from ..models.phonics import PhonicsRule
from .phonics_lesson_builder import PhonicsLessonBuilder
from .phonics_progress import PhonicsProgressReader
from .phonics_word_selector import PhonicsWordSelector


class PhonicsSessionEvaluator:
    """Evaluate repair transfer and summarize completed learner evidence."""

    def __init__(self, db: Session, progress_reader: PhonicsProgressReader):
        self.db = db
        self.word_selector = PhonicsWordSelector(db, progress_reader)

    @staticmethod
    def adjust_independent_check_feedback(
        repair_phase: Optional[str],
        is_correct: bool,
        effective_hint: bool,
        feedback: Dict[str, Any],
    ) -> None:
        if repair_phase != "independent_check":
            return
        if is_correct and not effective_hint:
            feedback["teacher_explanation"] = "这次换了一个词，也没有借助提示；你是自己把这个规则用出来的。"
            feedback["next_step"] = "这个错误通过了本课回访，稍后还会按复习节奏再见面。"
        elif is_correct:
            feedback["teacher_explanation"] = "这次答对了，但仍然借助了提示。"
            feedback["next_step"] = "先不算独立通过；下次会再用另一个词检查。"
        else:
            feedback["teacher_explanation"] = "换一个词、收起提示后，这个声音还没有稳定用出来。"
            feedback["next_step"] = "先不连续加题；系统会把这个规则放进下次优先复习。"

    def apply_repair(
        self,
        source_item: Dict[str, Any],
        session_items: List[Dict[str, Any]],
        current_index: int,
        repair_id: str,
        feedback: Dict[str, Any],
        lesson_builder: PhonicsLessonBuilder,
    ) -> None:
        """Insert one guided retry and at most one delayed independent check."""

        retry = copy.deepcopy(source_item)
        retry["is_scaffolded"] = True
        retry["used_hint_required"] = True
        retry["lesson_stage"] = "repair"
        retry["practice_kind"] = "repair"
        retry["repair_id"] = repair_id
        retry["repair_phase"] = "guided"
        retry["prompt"] = (
            f"只修这一个音块：{feedback['focused_segment']['grapheme']}。再试一次。"
        )
        session_items.insert(current_index + 1, retry)

        has_exit_check = any(
            candidate.get("repair_id") == repair_id
            and candidate.get("repair_phase") == "independent_check"
            for candidate in session_items
        )
        if not has_exit_check:
            exit_check = self.build_repair_exit_check(
                source_item,
                session_items,
                repair_id,
                lesson_builder,
            )
            if exit_check:
                # Keep the immediate, supported retry next.  The no-hint,
                # different-word check belongs at the end of the lesson so
                # guided performance is not mistaken for transfer.
                session_items.append(exit_check)

    def build_repair_exit_check(
        self,
        source_item: Dict[str, Any],
        session_items: List[Dict[str, Any]],
        repair_id: str,
        lesson_builder: PhonicsLessonBuilder,
    ) -> Optional[Dict[str, Any]]:
        """Build one bounded, different-word check after supported correction."""

        rule = (
            self.db.query(PhonicsRule)
            .filter(PhonicsRule.id == source_item["rule_id"])
            .first()
        )
        if not rule:
            return None
        candidates = [
            word
            for word in self.word_selector.ordered_practice_words(rule)
            if word.id != source_item["word_id"]
        ]
        if not candidates:
            return None
        used_word_ids = {
            item.get("word_id")
            for item in session_items
            if item.get("word_id")
        }
        transfer_word = next(
            (word for word in candidates if word.id not in used_word_ids),
            candidates[0],
        )
        check = lesson_builder.build_item(
            transfer_word,
            source_item["prompt_type"],
            "repair_check",
            "repair_check",
        )
        check.update(
            {
                "repair_id": repair_id,
                "repair_phase": "independent_check",
                "repair_source_word": source_item["word"],
                "prompt": (
                    f"提示已经收起。换一个词：在 {transfer_word.word} 中，"
                    f"{rule.grapheme} 表示什么声音？"
                    if source_item["prompt_type"] == "decoding"
                    else "提示已经收起。听一个新词，把它完整拼写出来。"
                ),
            }
        )
        return check

    @staticmethod
    def build_summary(
        items: List[Dict[str, Any]],
        answers: List[Dict[str, Any]],
        correct_count: int,
        feedback: Dict[str, Any],
    ) -> Dict[str, Any]:
        independent_answers = [
            answer
            for answer in answers
            if answer.get("repair_phase") != "guided"
            and not answer.get("used_hint")
        ]
        independent_correct = sum(
            answer["is_correct"] for answer in independent_answers
        )
        source_answers = [
            answer
            for answer in answers
            if answer.get("repair_phase") == "source_error"
            and answer.get("repair_id")
        ]
        repair_ids = list(
            dict.fromkeys(answer["repair_id"] for answer in source_answers)
        )
        check_answers = {
            answer["repair_id"]: answer
            for answer in answers
            if answer.get("repair_phase") == "independent_check"
            and answer.get("repair_id")
        }
        repaired_ids = {
            repair_id
            for repair_id, answer in check_answers.items()
            if answer["is_correct"] and not answer.get("used_hint")
        }
        repair_details = []
        for repair_id in repair_ids:
            sources = list(
                dict.fromkeys(
                    answer["word"]
                    for answer in source_answers
                    if answer["repair_id"] == repair_id
                )
            )
            check = check_answers.get(repair_id)
            repair_details.append(
                {
                    "source_words": sources,
                    "check_word": check["word"] if check else None,
                    "status": (
                        "passed"
                        if repair_id in repaired_ids
                        else "needs_review"
                    ),
                }
            )

        unresolved = len(repair_ids) - len(repaired_ids)
        if unresolved:
            recommendations = [
                f"还有 {unresolved} 个声音规则没有通过换词独立回访；"
                "系统不会把提示后重做算成掌握，下次会优先复习。"
            ]
        elif repaired_ids:
            recommendations = [
                f"有 {len(repaired_ids)} 个错误在换词并撤掉提示后独立答对，"
                "稍后仍会按复习节奏再检查。"
            ]
        else:
            recommendations = [feedback["next_step"]]

        return {
            "total_items": len(items),
            "correct_answers": correct_count,
            "accuracy_rate": round(correct_count / len(items) * 100, 1),
            "independent_items": len(independent_answers),
            "independent_correct_answers": independent_correct,
            "independent_accuracy_rate": round(
                independent_correct / len(independent_answers) * 100,
                1,
            )
            if independent_answers
            else 0.0,
            "practiced_rules": list(
                dict.fromkeys(
                    answer_item["grapheme"]
                    for answer_item in items
                    if answer_item["prompt_type"] in {"decoding", "encoding"}
                )
            ),
            "recommendations": recommendations,
            "story_completed": any(
                answer_item["prompt_type"] == "comprehension"
                for answer_item in items
            ),
            "guided_retries": sum(
                answer_item.get("is_scaffolded", False)
                for answer_item in items
            ),
            "repair_attempted": len(repair_ids),
            "repair_checks_completed": len(check_answers),
            "repaired_errors": len(repaired_ids),
            "unresolved_errors": unresolved,
            "repair_details": repair_details,
        }
