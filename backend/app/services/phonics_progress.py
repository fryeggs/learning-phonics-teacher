# -*- coding: utf-8 -*-
"""Read-only phonics evidence and learning-path projections."""

from datetime import date
from typing import Any, Callable, Dict, List, Sequence, Tuple

from sqlalchemy.orm import Session

from ..models.phonics import (
    PhonicsCertificationEvidence,
    PhonicsRule,
    PhonicsSkillEvidence,
)


def parse_word_id_set(value: str | None) -> set[int]:
    """Parse the compact, sorted word-id evidence representation."""

    return {int(item) for item in (value or "").split(",") if item}


PHASE_DEFINITIONS: Tuple[
    Tuple[str, str, Callable[[PhonicsRule], bool]],
    ...,
] = (
    ("starter", "起步拼读", lambda rule: rule.lesson_order <= 8),
    (
        "short-vowels",
        "短元音扩展",
        lambda rule: rule.lesson_order > 8
        and rule.unit_slug in {"consonants-1", "consonants-2", "short-vowels"},
    ),
    (
        "consonant-teams",
        "辅音组合",
        lambda rule: rule.unit_slug == "consonant-digraphs",
    ),
    (
        "long-vowels",
        "长元音结构",
        lambda rule: rule.unit_slug in {"split-digraphs", "long-vowels-1"},
    ),
    (
        "complex-vowels",
        "复杂元音",
        lambda rule: rule.unit_slug
        in {
            "vowel-teams",
            "long-vowels-4",
            "r-controlled-vowels",
            "alternate-vowels",
        },
    ),
    (
        "endings",
        "词尾与例外",
        lambda rule: rule.unit_slug
        in {"silent-letters", "word-endings", "tricky-words"},
    ),
)


class PhonicsProgressReader:
    """Project persisted evidence into certification and teaching-path views."""

    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def word_id_set(value: str | None) -> set[int]:
        return parse_word_id_set(value)

    def _active_rules(self) -> List[PhonicsRule]:
        return (
            self.db.query(PhonicsRule)
            .filter(PhonicsRule.is_active.is_(True))
            .order_by(PhonicsRule.lesson_order)
            .all()
        )

    def _evidence_maps(
        self,
        user_id: int,
    ) -> Tuple[
        Dict[Tuple[int, str], PhonicsSkillEvidence],
        Dict[Tuple[int, str], PhonicsCertificationEvidence],
    ]:
        rows = (
            self.db.query(PhonicsSkillEvidence)
            .filter(PhonicsSkillEvidence.user_id == user_id)
            .all()
        )
        by_key = {(row.rule_id, row.skill_mode): row for row in rows}
        certification_rows = (
            self.db.query(PhonicsCertificationEvidence)
            .filter(PhonicsCertificationEvidence.user_id == user_id)
            .all()
        )
        certification_by_key = {
            (row.rule_id, row.skill_mode): row for row in certification_rows
        }
        return by_key, certification_by_key

    def _project_rule_evidence(
        self,
        user_id: int,
        rules: Sequence[PhonicsRule],
    ) -> List[Dict[str, Any]]:
        by_key, certification_by_key = self._evidence_maps(user_id)
        result = []
        for rule in rules:
            modes = {}
            for mode in ("decoding", "encoding"):
                row = by_key.get((rule.id, mode))
                certification = certification_by_key.get((rule.id, mode))
                modes[mode] = {
                    "correct_count": row.correct_count if row else 0,
                    "total_attempts": row.total_attempts if row else 0,
                    "error_count": row.error_count if row else 0,
                    "independent_correct": (
                        certification.independent_correct if certification else 0
                    ),
                    "distinct_words": (
                        len(parse_word_id_set(certification.distinct_word_ids))
                        if certification
                        else 0
                    ),
                    "retention_confirmed": (
                        certification.retention_confirmed if certification else False
                    ),
                    "first_independent_date": (
                        certification.first_independent_date.isoformat()
                        if certification and certification.first_independent_date
                        else None
                    ),
                }
            has_independent = all(
                modes[mode]["independent_correct"] >= 3 for mode in modes
            )
            has_transfer = all(modes[mode]["distinct_words"] >= 2 for mode in modes)
            has_retention = all(modes[mode]["retention_confirmed"] for mode in modes)
            stage = (
                "secure"
                if has_independent and has_transfer and has_retention
                else "retention_due"
                if has_independent and has_transfer
                else "transfer_practice"
                if has_independent
                else "independent_practice"
            )
            retention_available = stage == "retention_due" and all(
                modes[mode]["first_independent_date"]
                and date.fromisoformat(modes[mode]["first_independent_date"]) < date.today()
                for mode in modes
            )
            result.append({
                "rule_id": rule.id,
                "grapheme": rule.grapheme,
                "unit_slug": rule.unit_slug,
                **modes,
                "is_secure": stage == "secure",
                "certification_stage": stage,
                "retention_available": retention_available,
            })
        return result

    def skill_evidence(self, user_id: int) -> Dict[str, Any]:
        return {
            "rules": self._project_rule_evidence(user_id, self._active_rules()),
        }

    @staticmethod
    def _project_phase_units(
        ordered_rules: Sequence[PhonicsRule],
        evidence: Dict[int, Dict[str, Any]],
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        units = []
        previous_secure = True
        focus_pool = []
        for phase_slug, phase_title, includes in PHASE_DEFINITIONS:
            phase_rules = [rule for rule in ordered_rules if includes(rule)]
            rule_evidence = [evidence[rule.id] for rule in phase_rules]
            secure_count = sum(item["is_secure"] for item in rule_evidence)
            is_secure = secure_count == len(rule_evidence)
            state = (
                "secure"
                if is_secure
                else "current"
                if previous_secure
                else "locked"
            )
            if state == "current" and not focus_pool:
                focus_pool = [item for item in rule_evidence if not item["is_secure"]]
            units.append({
                "slug": phase_slug,
                "title": phase_title,
                "state": state,
                "secure_rules": secure_count,
                "total_rules": len(rule_evidence),
                "readiness_percent": round(
                    secure_count / len(rule_evidence) * 100,
                    1,
                ),
            })
            previous_secure = previous_secure and is_secure
        return units, focus_pool

    @staticmethod
    def _project_teacher_plan(
        focus_pool: Sequence[Dict[str, Any]],
    ) -> Dict[str, Any]:
        due_retention = [item for item in focus_pool if item["retention_available"]]
        active_learning = [
            item
            for item in focus_pool
            if item["certification_stage"] != "retention_due"
        ]
        waiting_retention = [
            item
            for item in focus_pool
            if item["certification_stage"] == "retention_due"
        ]
        focus_rule = next(
            iter(due_retention or active_learning or waiting_retention),
            None,
        )
        if focus_rule:
            missing_direction = min(
                ("decoding", "encoding"),
                key=lambda mode: (
                    focus_rule[mode]["independent_correct"],
                    focus_rule[mode]["distinct_words"],
                    focus_rule[mode]["correct_count"],
                ),
            )
            direction_label = (
                "看词辨音" if missing_direction == "decoding" else "听音拼写"
            )
            plan_stage = focus_rule["certification_stage"]
            if plan_stage == "retention_due" and focus_rule["retention_available"]:
                next_action = (
                    f"进行 {focus_rule['grapheme']} 的跨天复测，先完成{direction_label}。"
                )
            elif plan_stage == "retention_due":
                next_action = (
                    f"{focus_rule['grapheme']} 今天已完成独立练习；"
                    "先做巩固，明天进行跨天复测。"
                )
            elif plan_stage == "transfer_practice":
                next_action = (
                    f"用不同单词迁移 {focus_rule['grapheme']}，继续完成{direction_label}。"
                )
            else:
                next_action = (
                    f"学习新规则 {focus_rule['grapheme']}，先完成{direction_label}。"
                )
        else:
            missing_direction = None
            plan_stage = "secure"
            next_action = "通过复习课保持已经认证的规则。"
        return {
            "rule_id": focus_rule["rule_id"] if focus_rule else None,
            "grapheme": focus_rule["grapheme"] if focus_rule else None,
            "missing_direction": missing_direction,
            "plan_stage": plan_stage,
            "next_action": next_action,
        }

    def learning_path(self, user_id: int) -> Dict[str, Any]:
        ordered_rules = self._active_rules()
        evidence = self._project_rule_evidence(user_id, ordered_rules)
        units, focus_pool = self._project_phase_units(
            ordered_rules,
            {item["rule_id"]: item for item in evidence},
        )
        return {
            "units": units,
            "teacher_plan": self._project_teacher_plan(focus_pool),
        }
