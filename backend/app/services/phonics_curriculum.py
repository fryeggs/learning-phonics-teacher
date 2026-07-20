# -*- coding: utf-8 -*-
"""Phonics curriculum synchronization, projection, and search."""

from typing import Any, Dict, List
from weakref import WeakSet

from sqlalchemy import and_, case, func, or_
from sqlalchemy.orm import Session, selectinload

from ..data.phonics_seed import PHONICS_RULES, UNIT_ORDER
from ..models.database import ensure_tables
from ..models.phonics import PhonicsProgress, PhonicsRule, PhonicsWord


SEEDED_DATABASE_BINDS: WeakSet = WeakSet()


class PhonicsCurriculumCatalog:
    """Maintain and query the reviewed curriculum reference data."""

    def __init__(self, db: Session):
        self.db = db

    def ensure_seed_data(self, force: bool = False) -> None:
        bind = self.db.get_bind()
        if not force and bind in SEEDED_DATABASE_BINDS:
            return
        ensure_tables(bind)
        for rule_data in PHONICS_RULES:
            rule = (
                self.db.query(PhonicsRule)
                .filter(PhonicsRule.slug == rule_data["slug"])
                .first()
            )
            if not rule:
                rule = PhonicsRule(slug=rule_data["slug"])
                self.db.add(rule)
            for field in (
                "unit_slug",
                "unit_title",
                "lesson_order",
                "title",
                "grapheme",
                "phoneme",
                "rule_type",
                "rule_summary",
                "teacher_tip",
                "common_mistake",
                "level",
            ):
                setattr(rule, field, rule_data[field])
            self.db.flush()
            seeded_words = set()
            for word_data in rule_data["words"]:
                seeded_words.add(word_data["word"])
                existing_word = (
                    self.db.query(PhonicsWord)
                    .filter(
                        and_(
                            PhonicsWord.rule_id == rule.id,
                            PhonicsWord.word == word_data["word"],
                        )
                    )
                    .first()
                )
                if not existing_word:
                    existing_word = PhonicsWord(
                        rule_id=rule.id,
                        word=word_data["word"],
                    )
                    self.db.add(existing_word)
                for field in (
                    "meaning",
                    "phoneme_segments",
                    "grapheme_segments",
                    "decoding_steps",
                    "spelling_hint",
                    "difficulty",
                    "is_tricky",
                ):
                    setattr(existing_word, field, word_data[field])
            stale_words = (
                self.db.query(PhonicsWord)
                .filter(PhonicsWord.rule_id == rule.id)
                .all()
            )
            for stale_word in stale_words:
                if stale_word.word in seeded_words:
                    continue
                has_progress = (
                    self.db.query(PhonicsProgress.id)
                    .filter(PhonicsProgress.word_id == stale_word.id)
                    .first()
                )
                if not has_progress:
                    self.db.delete(stale_word)
        self.db.commit()
        SEEDED_DATABASE_BINDS.add(bind)

    def get_curriculum(self) -> List[Dict[str, Any]]:
        self.ensure_seed_data()
        rules = (
            self.db.query(PhonicsRule)
            .options(selectinload(PhonicsRule.words))
            .filter(PhonicsRule.is_active == True)
            .order_by(PhonicsRule.lesson_order)
            .all()
        )
        units: Dict[str, Dict[str, Any]] = {}
        for rule in rules:
            unit = units.setdefault(
                rule.unit_slug,
                {
                    "slug": rule.unit_slug,
                    "title": rule.unit_title,
                    "rules": [],
                },
            )
            unit["rules"].append(rule.to_dict(include_words=True))
        unit_rank = {
            slug: index
            for index, (slug, _, _) in enumerate(UNIT_ORDER)
        }
        return sorted(
            units.values(),
            key=lambda unit: unit_rank.get(unit["slug"], len(unit_rank)),
        )

    def search(self, query: str) -> List[Dict[str, Any]]:
        self.ensure_seed_data()
        term = f"%{query.strip().lower()}%"
        exact_grapheme = query.strip().lower()
        rules = (
            self.db.query(PhonicsRule)
            .options(selectinload(PhonicsRule.words))
            .outerjoin(PhonicsWord)
            .filter(
                or_(
                    func.lower(PhonicsRule.grapheme).like(term),
                    func.lower(PhonicsRule.phoneme).like(term),
                    func.lower(PhonicsRule.rule_summary).like(term),
                    func.lower(PhonicsWord.word).like(term),
                )
            )
            .order_by(
                case(
                    (func.lower(PhonicsRule.grapheme) == exact_grapheme, 0),
                    else_=1,
                ),
                PhonicsRule.lesson_order,
            )
            .all()
        )
        return [rule.to_dict(include_words=True) for rule in rules]
