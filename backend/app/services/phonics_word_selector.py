# -*- coding: utf-8 -*-
"""Deterministic word selection policies for phonics study sessions."""

from datetime import datetime
import math
from typing import List, Tuple

from sqlalchemy import and_, or_
from sqlalchemy.orm import selectinload, Session

from ..data.phonics_seed import STARTER_PRACTICE_WORDS
from ..models.phonics import PhonicsProgress, PhonicsRule, PhonicsWord
from .phonics_progress import PhonicsProgressReader


class PhonicsWordSelector:
    """Choose curriculum words without building or persisting a lesson."""

    def __init__(self, db: Session, progress_reader: PhonicsProgressReader):
        self.db = db
        self.progress_reader = progress_reader

    def select_diagnostic_words(
        self,
        target_count: int,
        learner_stage: str = "auto",
    ) -> List[PhonicsWord]:
        rules = (
            self.db.query(PhonicsRule)
            .options(selectinload(PhonicsRule.words))
            .filter(PhonicsRule.is_active == True)
            .order_by(PhonicsRule.lesson_order)
            .all()
        )
        if not rules:
            return []
        windows = {
            "new": (0.0, 0.5),
            "some": (0.15, 0.8),
            "confident": (0.4, 1.0),
            "auto": (0.0, 1.0),
        }
        start_ratio, end_ratio = windows.get(learner_stage, windows["auto"])
        start = int((len(rules) - 1) * start_ratio)
        end = max(start + 1, math.ceil(len(rules) * end_ratio))
        pool = [rule for rule in rules[start:end] if rule.words]
        if not pool:
            pool = [rule for rule in rules if rule.words]
        indexes = [
            round(index * (len(pool) - 1) / max(1, target_count - 1))
            for index in range(target_count)
        ]
        selected = []
        seen = set()
        for index in indexes:
            rule = pool[index]
            word = sorted(rule.words, key=lambda item: (item.difficulty, item.id))[0]
            if word.id not in seen:
                selected.append(word)
                seen.add(word.id)
        if len(selected) < target_count:
            for rule in pool:
                word = sorted(rule.words, key=lambda item: (item.difficulty, item.id))[0]
                if word.id in seen:
                    continue
                selected.append(word)
                seen.add(word.id)
                if len(selected) == target_count:
                    break
        return selected

    def select_teacher_words(
        self,
        user_id: int,
        target_count: int,
    ) -> List[Tuple[PhonicsWord, str]]:
        path = self.progress_reader.learning_path(user_id)
        rule_id = path["teacher_plan"]["rule_id"]
        rule = (
            self.db.query(PhonicsRule)
            .options(selectinload(PhonicsRule.words))
            .filter(PhonicsRule.id == rule_id)
            .first()
        )
        if not rule or not rule.words:
            return [
                (word, "recall")
                for word in self.select_words(user_id, "review", target_count)
            ]

        if target_count == 1:
            return [(self.ordered_practice_words(rule)[0], "focus")]
        focus_count = min(target_count, max(1, math.ceil(target_count * 0.6)))
        recall_count = min(
            target_count - focus_count,
            max(1, round(target_count * 0.2)),
        )
        transfer_count = target_count - focus_count - recall_count

        focus_words = self.ordered_practice_words(rule)
        selections: List[Tuple[PhonicsWord, str]] = [
            (focus_words[index % len(focus_words)], "focus")
            for index in range(focus_count)
        ]

        recall_pool = []
        if rule.lesson_order <= 8:
            recall_pool = self.starter_recall_pool(rule.id)
        else:
            priority_rows = (
                self.db.query(PhonicsProgress)
                .filter(
                    PhonicsProgress.user_id == user_id,
                    PhonicsProgress.word_id.isnot(None),
                    or_(
                        PhonicsProgress.needs_practice == True,
                        PhonicsProgress.next_review <= datetime.now(),
                    ),
                )
                .order_by(
                    PhonicsProgress.needs_practice.desc(),
                    PhonicsProgress.next_review.asc(),
                )
                .all()
            )
            priority_ids = [row.word_id for row in priority_rows if row.word_id]
            if priority_ids:
                by_id = {
                    word.id: word
                    for word in self.db.query(PhonicsWord)
                    .filter(PhonicsWord.id.in_(priority_ids))
                    .all()
                }
                recall_pool.extend(
                    by_id[word_id]
                    for word_id in priority_ids
                    if word_id in by_id and by_id[word_id].rule_id != rule.id
                )
            recall_pool.extend(
                self.db.query(PhonicsWord)
                .join(PhonicsRule)
                .filter(
                    PhonicsRule.lesson_order <= rule.lesson_order,
                    PhonicsRule.id != rule.id,
                )
                .order_by(
                    PhonicsRule.lesson_order.desc(),
                    PhonicsWord.difficulty,
                    PhonicsWord.id,
                )
                .all()
            )
        if not recall_pool:
            recall_pool = focus_words
        selections.extend(
            (recall_pool[index % len(recall_pool)], "recall")
            for index in range(recall_count)
        )

        # Transfer applies the current, already introduced code in another word.
        selections.extend(
            (focus_words[(focus_count + index) % len(focus_words)], "transfer")
            for index in range(transfer_count)
        )

        # Put one recall first, then vary the remaining position pattern.
        order_rank = {"recall": 0, "focus": 1, "transfer": 2}
        selections.sort(key=lambda item: (order_rank[item[1]], item[0].id))
        if len(selections) > 3:
            head = selections[:1]
            rest = selections[1:]
            rest = rest[::2] + rest[1::2]
            selections = head + rest
        return selections[:target_count]

    @staticmethod
    def ordered_practice_words(rule: PhonicsRule) -> List[PhonicsWord]:
        """Prefer a reviewed cumulative word bank for the eight starter sounds."""

        words = list(rule.words)
        starter_order = (
            STARTER_PRACTICE_WORDS.get(rule.grapheme)
            if rule.lesson_order <= 8
            else None
        )
        if not starter_order:
            return sorted(words, key=lambda word: (word.difficulty, word.id))
        by_word = {word.word: word for word in words}
        reviewed = [by_word[word] for word in starter_order if word in by_word]
        return reviewed or sorted(words, key=lambda word: (word.difficulty, word.id))

    def starter_recall_pool(self, excluded_rule_id: int) -> List[PhonicsWord]:
        rules = (
            self.db.query(PhonicsRule)
            .options(selectinload(PhonicsRule.words))
            .filter(
                PhonicsRule.is_active == True,
                PhonicsRule.lesson_order <= 8,
                PhonicsRule.id != excluded_rule_id,
            )
            .order_by(PhonicsRule.lesson_order.desc())
            .all()
        )
        words = []
        for rule in rules:
            words.extend(self.ordered_practice_words(rule))
        return words

    def select_words(
        self,
        user_id: int,
        session_type: str,
        target_count: int,
    ) -> List[PhonicsWord]:
        query = self.db.query(PhonicsWord).join(PhonicsRule)
        priority_rows = (
            self.db.query(PhonicsProgress)
            .filter(
                and_(
                    PhonicsProgress.user_id == user_id,
                    PhonicsProgress.word_id.isnot(None),
                    or_(
                        PhonicsProgress.needs_practice == True,
                        PhonicsProgress.next_review <= datetime.now(),
                    ),
                )
            )
            .order_by(
                PhonicsProgress.needs_practice.desc(),
                PhonicsProgress.next_review.asc(),
            )
            .all()
        )
        priority_ids = [row.word_id for row in priority_rows if row.word_id]
        selected = []
        if priority_ids:
            priority_words = {
                word.id: word
                for word in query.filter(PhonicsWord.id.in_(priority_ids)).all()
            }
            selected = [
                priority_words[word_id]
                for word_id in priority_ids
                if word_id in priority_words
            ][:target_count]
        if session_type == "review" and selected:
            return selected
        remaining = target_count - len(selected)
        if remaining <= 0:
            return selected
        selected_ids = [word.id for word in selected]
        fill_query = query
        if selected_ids:
            fill_query = fill_query.filter(~PhonicsWord.id.in_(selected_ids))
        selected.extend(
            fill_query.order_by(
                PhonicsRule.lesson_order,
                PhonicsWord.difficulty,
                PhonicsWord.id,
            )
            .limit(remaining)
            .all()
        )
        return selected
