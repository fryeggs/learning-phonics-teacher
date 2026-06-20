# -*- coding: utf-8 -*-
"""Teacher-guided phonics curriculum and study service."""

from datetime import date, datetime, timedelta
import json
import re
from typing import Any, Dict, List, Optional, Tuple
import uuid

from sqlalchemy import and_, case, func, or_
from sqlalchemy.orm import Session

from ..data.phonics_seed import PHONICS_RULES, UNIT_ORDER
from ..models.database import Base
from ..models.phonics import (
    PhonicsCertificationEvidence,
    PhonicsDailyActivity,
    PhonicsIntroductionProgress,
    PhonicsProgress,
    PhonicsPronunciationAttempt,
    PhonicsRule,
    PhonicsSkillEvidence,
    PhonicsStudySession,
    PhonicsWord,
)


ACTIVE_PHONICS_SESSIONS: Dict[str, Dict[str, Any]] = {}


class PhonicsService:
    """Service for curriculum, sessions, teacher feedback, and progress."""

    def __init__(self, db: Session):
        self.db = db

    def ensure_seed_data(self) -> None:
        Base.metadata.create_all(bind=self.db.get_bind())
        for rule_data in PHONICS_RULES:
            rule = self.db.query(PhonicsRule).filter(PhonicsRule.slug == rule_data["slug"]).first()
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
                    .filter(and_(PhonicsWord.rule_id == rule.id, PhonicsWord.word == word_data["word"]))
                    .first()
                )
                if not existing_word:
                    existing_word = PhonicsWord(rule_id=rule.id, word=word_data["word"])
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
            stale_words = self.db.query(PhonicsWord).filter(PhonicsWord.rule_id == rule.id).all()
            for stale_word in stale_words:
                if stale_word.word in seeded_words:
                    continue
                has_progress = self.db.query(PhonicsProgress.id).filter(PhonicsProgress.word_id == stale_word.id).first()
                if not has_progress:
                    self.db.delete(stale_word)
        self.db.commit()

    def get_curriculum(self) -> List[Dict[str, Any]]:
        self.ensure_seed_data()
        rules = self.db.query(PhonicsRule).filter(PhonicsRule.is_active == True).order_by(PhonicsRule.lesson_order).all()
        units: Dict[str, Dict[str, Any]] = {}
        for rule in rules:
            unit = units.setdefault(
                rule.unit_slug,
                {"slug": rule.unit_slug, "title": rule.unit_title, "rules": []},
            )
            unit["rules"].append(rule.to_dict(include_words=True))
        unit_rank = {slug: index for index, (slug, _, _) in enumerate(UNIT_ORDER)}
        return sorted(units.values(), key=lambda unit: unit_rank.get(unit["slug"], len(unit_rank)))

    def search(self, query: str) -> List[Dict[str, Any]]:
        self.ensure_seed_data()
        term = f"%{query.strip().lower()}%"
        exact_grapheme = query.strip().lower()
        rules = (
            self.db.query(PhonicsRule)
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
                case((func.lower(PhonicsRule.grapheme) == exact_grapheme, 0), else_=1),
                PhonicsRule.lesson_order,
            )
            .all()
        )
        return [rule.to_dict(include_words=True) for rule in rules]

    def analyze_word(self, word: str) -> Dict[str, Any]:
        self.ensure_seed_data()
        normalized = "".join(char for char in (word or "").strip().lower() if char.isalpha())
        if not normalized:
            raise ValueError("Word is required")

        rules = self.db.query(PhonicsRule).filter(PhonicsRule.is_active == True).order_by(PhonicsRule.lesson_order).all()
        candidates = self._analysis_candidates(rules)
        phonemes_by_token: Dict[str, List[str]] = {}
        for token, _, rule in candidates:
            phonemes_by_token.setdefault(token, [])
            if rule.phoneme not in phonemes_by_token[token]:
                phonemes_by_token[token].append(rule.phoneme)
        split_matches = self._split_digraph_matches(normalized, rules)
        matches = []
        unknown_parts = []
        position = 0
        while position < len(normalized):
            match = self._match_at(normalized, position, candidates)
            if match:
                rule, grapheme, matched_text = match
                matches.append(self._analysis_match(rule, grapheme, matched_text, position, position + len(matched_text)))
                position += len(matched_text)
                continue
            unknown_parts.append({"text": normalized[position], "start": position, "end": position + 1})
            position += 1

        split_vowel_positions = {
            split_position
            for split_match in split_matches
            for split_position in (split_match["start"], split_match["end"] - 1)
        }
        matches = [
            match
            for match in matches
            if not (len(match["text"]) == 1 and match["start"] in split_vowel_positions)
        ]
        combined_matches = sorted(matches + split_matches, key=lambda item: (item["start"], -len(item["text"])))
        for match in combined_matches:
            match["possible_phonemes"] = phonemes_by_token.get(match["text"], [match["phoneme"]])
        covered_positions = {
            covered
            for match in combined_matches
            for covered in range(match["start"], match["end"])
        }
        coverage_percent = round(len(covered_positions) / len(normalized) * 100, 1)
        is_tricky = any(match["rule_type"] == "tricky-word" for match in combined_matches)
        has_ambiguity = any(len(match["possible_phonemes"]) > 1 for match in combined_matches)
        syllable_count = self._syllable_count_hint(normalized, split_matches)
        return {
            "word": normalized,
            "matches": combined_matches,
            "unknown_parts": unknown_parts,
            "coverage_percent": coverage_percent,
            "is_tricky": is_tricky,
            "confidence": "tricky" if is_tricky else "review" if has_ambiguity or unknown_parts else "high",
            "syllable_count_hint": syllable_count,
            "syllable_steps": [
                "标出每个元音字母或元音组合。",
                f"慢慢拍读这个单词，预计有约 {syllable_count} 个发音节拍。",
                "逐个音节拼读，再把音节连起来，核对整个单词的读音。",
            ],
            "teacher_steps": self._teacher_steps(normalized, combined_matches, unknown_parts),
            "spelling_steps": self._spelling_steps(normalized, combined_matches, unknown_parts),
        }

    def start_session(self, user_id: int, session_type: str = "adaptive", target_count: int = 10) -> Dict[str, Any]:
        self.ensure_seed_data()
        if session_type == "diagnostic":
            words = self._select_diagnostic_words(target_count)
        elif session_type == "teacher":
            words = self._select_teacher_words(user_id, target_count)
        else:
            words = self._select_words(user_id, session_type, target_count)
        if not words:
            raise ValueError("No phonics words available")
        session_id = str(uuid.uuid4())
        items = [
            self._build_item(word, "decoding" if session_type in {"diagnostic", "teacher"} and index % 2 == 0 else "encoding")
            for index, word in enumerate(words)
        ]
        mode_counts = {
            mode: sum(item["prompt_type"] == mode for item in items)
            for mode in ("decoding", "encoding")
        }
        sampled_units = list(dict.fromkeys(word.rule.unit_slug for word in words))
        self.db.query(PhonicsStudySession).filter(
            and_(PhonicsStudySession.user_id == user_id, PhonicsStudySession.status == "active")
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
        self.db.commit()
        return {
            "session_id": session_id,
            "session_type": session_type,
            "total_items": len(items),
            "current_item": items[0],
            "teacher_message": "先找字母组合，说出对应声音，再从左到右拼读。",
            "progress": {"current": 1, "total": len(items), "correct": 0, "percentage": 0},
            "mode_counts": mode_counts,
            "sampled_units": sampled_units,
        }

    def submit_answer(self, user_id: int, session_id: str, answer: str, response_time: Optional[float] = None, used_hint: bool = False) -> Dict[str, Any]:
        row = self.db.query(PhonicsStudySession).filter(
            and_(
                PhonicsStudySession.session_id == session_id,
                PhonicsStudySession.user_id == user_id,
                PhonicsStudySession.status == "active",
            )
        ).first()
        if not row:
            raise ValueError("Session not found")
        items = json.loads(row.items_json)
        answers = json.loads(row.answers_json)
        item = items[row.current_index]
        normalized = self._normalize_answer(answer, item["prompt_type"])
        expected = self._normalize_answer(item["expected_answer"], item["prompt_type"])
        is_correct = normalized == expected
        self._update_progress(user_id, item["rule_id"], item["word_id"], is_correct)
        self._record_skill_evidence(user_id, item["rule_id"], item["word_id"], item["prompt_type"], is_correct, used_hint)
        self._record_daily_activity(user_id, is_correct)
        feedback = self._feedback(item, answer, is_correct)
        answers.append({"word": item["word"], "answer": answer, "is_correct": is_correct})
        if is_correct:
            row.correct_count += 1
        row.current_index += 1
        row.answers_json = json.dumps(answers, ensure_ascii=False)
        if row.current_index >= len(items):
            summary = {
                "total_items": len(items),
                "correct_answers": row.correct_count,
                "accuracy_rate": round(row.correct_count / len(items) * 100, 1),
                "practiced_rules": list({answer_item["grapheme"] for answer_item in items}),
                "recommendations": [feedback["next_step"]],
            }
            row.status = "completed"
            row.completed_at = datetime.now()
            self.db.commit()
            return {
                "session_completed": True,
                "is_correct": is_correct,
                "feedback": feedback,
                "summary": summary,
            }
        self.db.commit()
        next_item = items[row.current_index]
        return {
            "session_completed": False,
            "is_correct": is_correct,
            "feedback": feedback,
            "next_item": next_item,
            "progress": {
                "current": row.current_index + 1,
                "total": len(items),
                "correct": row.correct_count,
                "percentage": round(row.current_index / len(items) * 100, 1),
            },
        }

    def get_current_session(self, user_id: int) -> Optional[Dict[str, Any]]:
        Base.metadata.create_all(bind=self.db.get_bind())
        row = (
            self.db.query(PhonicsStudySession)
            .filter(and_(PhonicsStudySession.user_id == user_id, PhonicsStudySession.status == "active"))
            .order_by(PhonicsStudySession.started_at.desc(), PhonicsStudySession.id.desc())
            .first()
        )
        if not row:
            return None
        items = json.loads(row.items_json)
        upgraded = False
        for item in items:
            if item.get("prompt_type") != "decoding" or item.get("answer_choices"):
                continue
            word = self.db.query(PhonicsWord).filter(PhonicsWord.id == item["word_id"]).first()
            if word:
                item["answer_choices"] = self._build_decoding_choices(word)
                upgraded = True
        if upgraded:
            row.items_json = json.dumps(items, ensure_ascii=False)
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

    def record_pronunciation_attempt(self, user_id: int, target_word: str, transcript: str, is_recognized: bool) -> Dict[str, Any]:
        self.ensure_seed_data()
        normalized_target = (target_word or "").strip().lower()
        exists = self.db.query(PhonicsWord.id).filter(func.lower(PhonicsWord.word) == normalized_target).first()
        if not exists:
            raise ValueError("课程中没有这个练习词")
        attempt = PhonicsPronunciationAttempt(
            user_id=user_id,
            target_word=normalized_target,
            transcript=(transcript or "").strip().lower(),
            is_recognized=bool(is_recognized),
        )
        self.db.add(attempt)
        self.db.commit()
        return self.get_pronunciation_summary(user_id)

    def get_pronunciation_summary(self, user_id: int) -> Dict[str, Any]:
        query = self.db.query(PhonicsPronunciationAttempt).filter(PhonicsPronunciationAttempt.user_id == user_id)
        latest = query.order_by(PhonicsPronunciationAttempt.id.desc()).first()
        recognized = query.filter(PhonicsPronunciationAttempt.is_recognized == True).count()
        return {
            "total_attempts": query.count(),
            "recognized_attempts": recognized,
            "latest": {
                "target_word": latest.target_word,
                "transcript": latest.transcript,
                "is_recognized": latest.is_recognized,
                "created_at": latest.created_at.isoformat() if latest.created_at else None,
            } if latest else None,
        }

    def get_dashboard(self, user_id: int, daily_goal: int = 10) -> Dict[str, Any]:
        self.ensure_seed_data()
        total_rules = self.db.query(PhonicsRule).count()
        progress_rows = self.db.query(PhonicsProgress).filter(PhonicsProgress.user_id == user_id).all()
        learned_rule_ids = {row.rule_id for row in progress_rows}
        certified_rules = [item for item in self.get_skill_evidence(user_id)["rules"] if item["is_secure"]]
        needs_practice = [row for row in progress_rows if row.needs_practice]
        due_reviews = [
            row
            for row in progress_rows
            if row.next_review is not None and row.next_review <= datetime.now()
        ]
        current_unit = "consonants-1"
        next_rule = self.db.query(PhonicsRule).order_by(PhonicsRule.lesson_order).first()
        if next_rule:
            current_unit = next_rule.unit_slug
        today_activity = (
            self.db.query(PhonicsDailyActivity)
            .filter(
                and_(
                    PhonicsDailyActivity.user_id == user_id,
                    PhonicsDailyActivity.activity_date == date.today(),
                )
            )
            .first()
        )
        completed_today = today_activity.attempts if today_activity else 0
        daily_goal = max(1, min(60, int(daily_goal)))
        remaining = max(0, daily_goal - completed_today)
        recommendation = self._recommendation(needs_practice, due_reviews)
        return {
            "total_rules": total_rules,
            "learned_rules": len(learned_rule_ids),
            "mastered_rules": len(certified_rules),
            "due_reviews": len(due_reviews),
            "needs_practice": len(needs_practice),
            "current_unit": current_unit,
            "recent_accuracy": self._recent_accuracy(progress_rows),
            "recommendation": recommendation,
            "daily_goal": daily_goal,
            "completed_today": completed_today,
            "streak_days": self._study_streak(user_id),
            "pronunciation": self.get_pronunciation_summary(user_id),
            "daily_plan": {
                "remaining": remaining,
                "status": "complete" if remaining == 0 else "in_progress",
                "focus": recommendation,
            },
        }

    def get_progress(self, user_id: int) -> Dict[str, Any]:
        self.ensure_seed_data()
        units = self.get_curriculum()
        rows = self.db.query(PhonicsProgress).filter(PhonicsProgress.user_id == user_id).all()
        by_rule = {row.rule_id: row for row in rows}
        certification_by_rule = {
            item["rule_id"]: item for item in self.get_skill_evidence(user_id)["rules"]
        }
        unit_progress = []
        for unit in units:
            counts = {"new": 0, "learning": 0, "reviewing": 0, "mastered": 0, "needs_practice": 0}
            for rule in unit["rules"]:
                row = by_rule.get(rule["id"])
                if not row:
                    counts["new"] += 1
                else:
                    certified = certification_by_rule[rule["id"]]["is_secure"]
                    level = "mastered" if certified else "learning" if row.mastery_level == "mastered" else row.mastery_level
                    counts[level] = counts.get(level, 0) + 1
                    if row.needs_practice:
                        counts["needs_practice"] += 1
            unit_progress.append({"slug": unit["slug"], "title": unit["title"], "counts": counts})
        return {"units": unit_progress, "dashboard": self.get_dashboard(user_id)}

    def get_skill_evidence(self, user_id: int) -> Dict[str, Any]:
        self.ensure_seed_data()
        rows = self.db.query(PhonicsSkillEvidence).filter(PhonicsSkillEvidence.user_id == user_id).all()
        by_key = {(row.rule_id, row.skill_mode): row for row in rows}
        certification_rows = self.db.query(PhonicsCertificationEvidence).filter(PhonicsCertificationEvidence.user_id == user_id).all()
        certification_by_key = {(row.rule_id, row.skill_mode): row for row in certification_rows}
        rules = self.db.query(PhonicsRule).filter(PhonicsRule.is_active == True).order_by(PhonicsRule.lesson_order).all()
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
                    "independent_correct": certification.independent_correct if certification else 0,
                    "distinct_words": len(self._word_id_set(certification.distinct_word_ids)) if certification else 0,
                    "retention_confirmed": certification.retention_confirmed if certification else False,
                    "first_independent_date": certification.first_independent_date.isoformat() if certification and certification.first_independent_date else None,
                }
            has_independent = all(modes[mode]["independent_correct"] >= 3 for mode in modes)
            has_transfer = all(modes[mode]["distinct_words"] >= 2 for mode in modes)
            has_retention = all(modes[mode]["retention_confirmed"] for mode in modes)
            stage = "secure" if has_independent and has_transfer and has_retention else "retention_due" if has_independent and has_transfer else "transfer_practice" if has_independent else "independent_practice"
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
        return {"rules": result}

    def get_learning_path(self, user_id: int) -> Dict[str, Any]:
        evidence = {item["rule_id"]: item for item in self.get_skill_evidence(user_id)["rules"]}
        ordered_rules = (
            self.db.query(PhonicsRule)
            .filter(PhonicsRule.is_active == True)
            .order_by(PhonicsRule.lesson_order)
            .all()
        )
        phase_definitions = [
            ("starter", "起步拼读", lambda rule: rule.lesson_order <= 8),
            (
                "short-vowels",
                "短元音扩展",
                lambda rule: rule.lesson_order > 8
                and rule.unit_slug in {"consonants-1", "consonants-2", "short-vowels"},
            ),
            ("consonant-teams", "辅音组合", lambda rule: rule.unit_slug == "consonant-digraphs"),
            (
                "long-vowels",
                "长元音结构",
                lambda rule: rule.unit_slug in {"split-digraphs", "long-vowels-1"},
            ),
            (
                "complex-vowels",
                "复杂元音",
                lambda rule: rule.unit_slug
                in {"vowel-teams", "long-vowels-4", "r-controlled-vowels", "alternate-vowels"},
            ),
            (
                "endings",
                "词尾与例外",
                lambda rule: rule.unit_slug in {"silent-letters", "word-endings", "tricky-words"},
            ),
        ]
        units = []
        previous_secure = True
        focus_pool = []
        for phase_slug, phase_title, includes in phase_definitions:
            phase_rules = [rule for rule in ordered_rules if includes(rule)]
            rule_evidence = [evidence[rule.id] for rule in phase_rules]
            secure_count = sum(item["is_secure"] for item in rule_evidence)
            is_secure = secure_count == len(rule_evidence)
            state = "secure" if is_secure else "current" if previous_secure else "locked"
            if state == "current" and not focus_pool:
                focus_pool = [item for item in rule_evidence if not item["is_secure"]]
            units.append({
                "slug": phase_slug,
                "title": phase_title,
                "state": state,
                "secure_rules": secure_count,
                "total_rules": len(rule_evidence),
                "readiness_percent": round(secure_count / len(rule_evidence) * 100, 1),
            })
            previous_secure = previous_secure and is_secure
        due_retention = [item for item in focus_pool if item["retention_available"]]
        active_learning = [item for item in focus_pool if item["certification_stage"] != "retention_due"]
        waiting_retention = [item for item in focus_pool if item["certification_stage"] == "retention_due"]
        focus_rule = next(iter(due_retention or active_learning or waiting_retention), None)
        if focus_rule:
            decoding = focus_rule["decoding"]
            encoding = focus_rule["encoding"]
            missing_direction = min(
                ("decoding", "encoding"),
                key=lambda mode: (
                    focus_rule[mode]["independent_correct"],
                    focus_rule[mode]["distinct_words"],
                    focus_rule[mode]["correct_count"],
                ),
            )
            direction_label = "看词辨音" if missing_direction == "decoding" else "听音拼写"
            plan_stage = focus_rule["certification_stage"]
            if plan_stage == "retention_due" and focus_rule["retention_available"]:
                next_action = f"进行 {focus_rule['grapheme']} 的跨天复测，先完成{direction_label}。"
            elif plan_stage == "retention_due":
                next_action = f"{focus_rule['grapheme']} 今天已完成独立练习；先做巩固，明天进行跨天复测。"
            elif plan_stage == "transfer_practice":
                next_action = f"用不同单词迁移 {focus_rule['grapheme']}，继续完成{direction_label}。"
            else:
                next_action = f"学习新规则 {focus_rule['grapheme']}，先完成{direction_label}。"
        else:
            missing_direction = None
            plan_stage = "secure"
            next_action = "通过复习课保持已经认证的规则。"
        return {
            "units": units,
            "teacher_plan": {
                "rule_id": focus_rule["rule_id"] if focus_rule else None,
                "grapheme": focus_rule["grapheme"] if focus_rule else None,
                "missing_direction": missing_direction,
                "plan_stage": plan_stage,
                "next_action": next_action,
            },
        }

    def get_foundation_status(self, user_id: int) -> Dict[str, Any]:
        self.ensure_seed_data()
        starter_rules = (
            self.db.query(PhonicsRule)
            .filter(
                PhonicsRule.is_active == True,
                PhonicsRule.lesson_order <= 8,
            )
            .order_by(PhonicsRule.lesson_order)
            .all()
        )
        progress_by_rule = {
            row.rule_id: row
            for row in self.db.query(PhonicsIntroductionProgress)
            .filter(PhonicsIntroductionProgress.user_id == user_id)
            .all()
        }
        items = []
        for rule in starter_rules:
            audio = rule.to_dict(include_words=True)
            if audio["sound_playback_kind"] != "human-recording" or not audio["sound_audio_urls"]:
                raise ValueError(f"起步音 {rule.grapheme} 缺少已核验的独立真人音频")
            row = progress_by_rule.get(rule.id)
            anchor = rule.words[0]
            items.append({
                "rule_id": rule.id,
                "grapheme": rule.grapheme,
                "phoneme": rule.phoneme,
                "sound_audio_urls": audio["sound_audio_urls"],
                "sound_playback_kind": audio["sound_playback_kind"],
                "anchor_word": anchor.word,
                "anchor_meaning": anchor.meaning,
                "heard_count": row.heard_count if row else 0,
                "repetition_count": row.repetition_count if row else 0,
                "completed": bool(row and row.completed_at),
            })
        completed_count = sum(item["completed"] for item in items)
        return {
            "items": items,
            "next_item": next((item for item in items if not item["completed"]), None),
            "completed_count": completed_count,
            "total_count": len(items),
            "is_complete": completed_count == len(items),
        }

    def complete_foundation_sound(
        self,
        user_id: int,
        rule_id: int,
        heard_count: int,
        repetition_count: int,
    ) -> Dict[str, Any]:
        if heard_count < 1 or repetition_count < 3:
            raise ValueError("必须先听示范音，并完成至少三次跟读")
        rule = self.db.query(PhonicsRule).filter(
            PhonicsRule.id == rule_id,
            PhonicsRule.is_active == True,
            PhonicsRule.lesson_order <= 8,
        ).first()
        if not rule:
            raise ValueError("该规则不属于起步声音组")
        row = self.db.query(PhonicsIntroductionProgress).filter(
            PhonicsIntroductionProgress.user_id == user_id,
            PhonicsIntroductionProgress.rule_id == rule_id,
        ).first()
        if not row:
            row = PhonicsIntroductionProgress(user_id=user_id, rule_id=rule_id)
            self.db.add(row)
        row.heard_count = max(row.heard_count or 0, heard_count)
        row.repetition_count = max(row.repetition_count or 0, repetition_count)
        row.completed_at = row.completed_at or datetime.now()
        self.db.commit()
        return self.get_foundation_status(user_id)

    def _select_diagnostic_words(self, target_count: int) -> List[PhonicsWord]:
        rules = self.db.query(PhonicsRule).filter(PhonicsRule.is_active == True).order_by(PhonicsRule.lesson_order).all()
        representatives = []
        seen_units = set()
        for rule in rules:
            if rule.unit_slug in seen_units or not rule.words:
                continue
            representatives.append(sorted(rule.words, key=lambda word: (word.difficulty, word.id))[0])
            seen_units.add(rule.unit_slug)
            if len(representatives) >= target_count:
                break
        return representatives

    def _select_teacher_words(self, user_id: int, target_count: int) -> List[PhonicsWord]:
        path = self.get_learning_path(user_id)
        rule_id = path["teacher_plan"]["rule_id"]
        rule = self.db.query(PhonicsRule).filter(PhonicsRule.id == rule_id).first()
        if not rule or not rule.words:
            return self._select_words(user_id, "review", target_count)
        words = sorted(rule.words, key=lambda word: (word.difficulty, word.id))
        return [words[index % len(words)] for index in range(target_count)]

    def get_active_session_items(self, session_id: str) -> List[Dict[str, Any]]:
        row = self.db.query(PhonicsStudySession).filter(
            and_(PhonicsStudySession.session_id == session_id, PhonicsStudySession.status == "active")
        ).first()
        if not row:
            raise ValueError("Session not found")
        return json.loads(row.items_json)

    def _select_words(self, user_id: int, session_type: str, target_count: int) -> List[PhonicsWord]:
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
            .order_by(PhonicsProgress.needs_practice.desc(), PhonicsProgress.next_review.asc())
            .all()
        )
        priority_ids = [row.word_id for row in priority_rows if row.word_id]
        selected = []
        if priority_ids:
            priority_words = {word.id: word for word in query.filter(PhonicsWord.id.in_(priority_ids)).all()}
            selected = [priority_words[word_id] for word_id in priority_ids if word_id in priority_words][:target_count]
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
            fill_query.order_by(PhonicsRule.lesson_order, PhonicsWord.difficulty, PhonicsWord.id).limit(remaining).all()
        )
        return selected

    def _build_item(self, word: PhonicsWord, prompt_type: str = "encoding") -> Dict[str, Any]:
        rule = word.rule
        is_decoding = prompt_type == "decoding"
        grapheme_segments = word.grapheme_segments.split("|")
        phoneme_segments = word.phoneme_segments.split("|")
        sound_map = [
            {
                "grapheme": grapheme,
                "phoneme": phoneme,
                **self._segment_role(grapheme, phoneme, word.is_tricky),
            }
            for grapheme, phoneme in zip(grapheme_segments, phoneme_segments)
        ]
        item = {
            "rule_id": rule.id,
            "word_id": word.id,
            "word": word.word,
            "meaning": word.meaning,
            "grapheme": rule.grapheme,
            "phoneme": rule.phoneme,
            "rule_title": rule.title,
            "rule_summary": rule.rule_summary,
            "teacher_tip": rule.teacher_tip,
            "common_mistake": rule.common_mistake,
            "phoneme_segments": phoneme_segments,
            "grapheme_segments": grapheme_segments,
            "sound_map": sound_map,
            "blend_text": f"{' '.join(phoneme_segments)} → {word.word}",
            "decoding_steps": word.decoding_steps.split("|"),
            "spelling_hint": word.spelling_hint,
            "prompt_type": prompt_type,
            "prompt": f"在 {word.word} 中，{rule.grapheme} 表示什么声音？" if is_decoding else "听单词发音，把它完整拼写出来。",
            "expected_answer": rule.phoneme if is_decoding else word.word,
        }
        if is_decoding:
            item["answer_choices"] = self._build_decoding_choices(word)
        return item

    def _build_decoding_choices(self, word: PhonicsWord) -> List[Dict[str, Any]]:
        target_rule = word.rule
        candidates = (
            self.db.query(PhonicsRule)
            .filter(
                and_(
                    PhonicsRule.is_active == True,
                    PhonicsRule.id != target_rule.id,
                    PhonicsRule.phoneme != target_rule.phoneme,
                )
            )
            .order_by(
                case((PhonicsRule.rule_type == target_rule.rule_type, 0), else_=1),
                func.abs(PhonicsRule.lesson_order - target_rule.lesson_order),
                PhonicsRule.id,
            )
            .all()
        )
        selected_rules = [target_rule]
        seen_phonemes = {target_rule.phoneme}
        for candidate in candidates:
            if candidate.phoneme in seen_phonemes or not candidate.words:
                continue
            selected_rules.append(candidate)
            seen_phonemes.add(candidate.phoneme)
            if len(selected_rules) == 3:
                break
        if len(selected_rules) != 3:
            raise ValueError("Not enough distinct phonics sounds for decoding choices")

        choices = []
        for rule in selected_rules:
            anchor_words = sorted(rule.words, key=lambda item: (item.word == word.word, item.difficulty, item.id))
            anchor = anchor_words[0]
            audio = rule.to_dict()
            choices.append({
                "value": rule.phoneme,
                "phoneme": rule.phoneme,
                "grapheme": rule.grapheme,
                "anchor_word": anchor.word,
                "anchor_meaning": anchor.meaning,
                "sound_audio_url": audio["sound_audio_url"],
                "sound_audio_kind": audio["sound_audio_kind"],
                "sound_audio_urls": audio["sound_audio_urls"],
                "sound_playback_kind": audio["sound_playback_kind"],
            })

        offset = word.id % len(choices)
        return choices[offset:] + choices[:offset]

    def _segment_role(self, grapheme: str, phoneme: str, is_tricky: bool = False) -> Dict[str, str]:
        if is_tricky:
            return {"role": "irregular", "role_label": "不规则词"}
        if phoneme == "/∅/":
            return {"role": "silent", "role_label": "不发音字母"}
        letters = grapheme.replace("_", "")
        has_vowel = any(letter in "aeiou" for letter in letters)
        if has_vowel:
            if len(letters) > 1:
                return {"role": "vowel-team", "role_label": "元音字母组合"}
            return {"role": "vowel", "role_label": "元音"}
        if len(letters) > 1:
            return {"role": "consonant-team", "role_label": "辅音字母组合"}
        return {"role": "consonant", "role_label": "辅音"}

    def _normalize_answer(self, answer: str, prompt_type: str) -> str:
        normalized = (answer or "").strip().lower()
        if prompt_type == "decoding":
            return normalized.replace("/", "").replace(" ", "")
        return "".join(character for character in normalized if character.isalpha())

    def _record_skill_evidence(self, user_id: int, rule_id: int, word_id: int, skill_mode: str, is_correct: bool, used_hint: bool) -> None:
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
            word_ids = self._word_id_set(certification.distinct_word_ids)
            word_ids.add(word_id)
            certification.distinct_word_ids = ",".join(str(value) for value in sorted(word_ids))
            if certification.first_independent_date and certification.first_independent_date < date.today():
                certification.retention_confirmed = True
            elif not certification.first_independent_date:
                certification.first_independent_date = date.today()
        self.db.commit()

    def _word_id_set(self, value: Optional[str]) -> set[int]:
        return {int(item) for item in (value or "").split(",") if item}

    def _update_progress(self, user_id: int, rule_id: int, word_id: int, is_correct: bool) -> None:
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
            row.needs_practice = False
            row.mastery_level = "mastered" if row.correct_count >= 2 else "learning"
            row.next_review = datetime.now() + timedelta(days=3 if row.mastery_level == "mastered" else 1)
        else:
            row.error_count += 1
            row.needs_practice = True
            row.mastery_level = "reviewing"
            row.next_review = datetime.now() + timedelta(hours=6)
        self.db.commit()

    def _record_daily_activity(self, user_id: int, is_correct: bool) -> None:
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

    def _study_streak(self, user_id: int) -> int:
        days = {
            row.activity_date
            for row in self.db.query(PhonicsDailyActivity)
            .filter(PhonicsDailyActivity.user_id == user_id)
            .all()
        }
        cursor = date.today()
        if cursor not in days and cursor - timedelta(days=1) in days:
            cursor -= timedelta(days=1)
        streak = 0
        while cursor in days:
            streak += 1
            cursor -= timedelta(days=1)
        return streak

    def _feedback(self, item: Dict[str, Any], answer: str, is_correct: bool) -> Dict[str, Any]:
        if is_correct:
            return {
                "category": "correct",
                "teacher_explanation": f"回答正确。{item['word']} 中的 {item['grapheme']} 表示 {item['phoneme']}。",
                "next_step": "下一题继续按“找字母组合、说声音、连读”的顺序完成。",
                "focused_review": None,
            }
        category = "wrong_grapheme"
        expected = item["expected_answer"]
        if len(answer or "") == len(expected):
            category = "spelling_mismatch"
        if item["rule_summary"].lower().find("short") >= 0:
            category = "short_long_vowel_confusion"
        return {
            "category": category,
            "teacher_explanation": f"这次还没答对。正确答案是 {expected}。{item['spelling_hint']}",
            "next_step": f"把声音放慢，再把 {item['phoneme']} 对应成 {item['grapheme']}。",
            "focused_review": item["grapheme"],
        }

    def _recent_accuracy(self, rows: List[PhonicsProgress]) -> float:
        attempts = sum(row.total_attempts for row in rows)
        if attempts == 0:
            return 0.0
        correct = sum(row.correct_count for row in rows)
        return round(correct / attempts * 100, 1)

    def _recommendation(self, needs_practice: List[PhonicsProgress], due_reviews: List[PhonicsProgress]) -> str:
        if needs_practice:
            return "先复习薄弱字母组合，再学习新规则。"
        if due_reviews:
            return "开始复习课，巩固已经学过的规则。"
        return "按老师安排开始下一轮自然拼读学习。"

    def _analysis_candidates(self, rules: List[PhonicsRule]) -> List[Tuple[str, str, PhonicsRule]]:
        candidates = []
        for rule in rules:
            grapheme = rule.grapheme.lower()
            if grapheme.startswith("long-") or "_" in grapheme:
                continue
            for token in grapheme.split("/"):
                if token:
                    candidates.append((token, grapheme, rule))
        return sorted(candidates, key=lambda item: (-len(item[0]), item[2].lesson_order))

    def _syllable_count_hint(self, word: str, split_matches: List[Dict[str, Any]]) -> int:
        vowel_groups = re.findall(r"[aeiou]+|(?<!^)[y]", word)
        count = len(vowel_groups)
        if split_matches and word.endswith("e"):
            count -= 1
        return max(1, count)

    def _match_at(
        self,
        word: str,
        position: int,
        candidates: List[Tuple[str, str, PhonicsRule]],
    ) -> Optional[Tuple[PhonicsRule, str, str]]:
        for token, grapheme, rule in candidates:
            if rule.rule_type == "tricky-word" and not (position == 0 and token == word):
                continue
            if word.startswith(token, position):
                return rule, grapheme, token
        return None

    def _split_digraph_matches(self, word: str, rules: List[PhonicsRule]) -> List[Dict[str, Any]]:
        by_grapheme = {rule.grapheme.lower(): rule for rule in rules if "_" in rule.grapheme}
        matches = []
        for grapheme, rule in by_grapheme.items():
            first, last = grapheme.split("_", 1)
            if not first or not last:
                continue
            for start, letter in enumerate(word):
                if letter != first:
                    continue
                end = word.find(last, start + 2)
                if end == -1 or end != len(word) - 1:
                    continue
                matches.append(self._analysis_match(rule, grapheme, word[start:end + 1], start, end + 1))
        return matches

    def _analysis_match(
        self,
        rule: PhonicsRule,
        grapheme: str,
        text: str,
        start: int,
        end: int,
    ) -> Dict[str, Any]:
        return {
            "rule_id": rule.id,
            "grapheme": grapheme,
            "text": text,
            "phoneme": rule.phoneme,
            "rule_title": rule.title,
            "rule_summary": rule.rule_summary,
            "teacher_tip": rule.teacher_tip,
            "rule_type": rule.rule_type,
            "start": start,
            "end": end,
        }

    def _teacher_steps(
        self,
        word: str,
        matches: List[Dict[str, Any]],
        unknown_parts: List[Dict[str, Any]],
    ) -> List[str]:
        steps = ["先找最长的字母组合，再从左到右拼读。"]
        for match in matches:
            if match["rule_type"] == "tricky-word":
                steps.append(f"{word} 是不规则词，整体读作 {match['phoneme']}，同时观察完整拼写。")
                continue
            if len(match.get("possible_phonemes", [])) > 1:
                options = " or ".join(match["possible_phonemes"])
                steps.append(f"{match['text']} 可能表示 {options}；先核对完整单词，再选择合适的读音。")
                continue
            if "_" in match["grapheme"]:
                steps.append(f"在 {word} 中，{match['grapheme']} 跨越 {match['text']}，共同表示 {match['phoneme']}。")
            else:
                steps.append(f"{match['text']} 表示声音 {match['phoneme']}。")
        if unknown_parts:
            unknown = ", ".join(part["text"] for part in unknown_parts)
            steps.append(f"把 {unknown} 标记出来交给老师复查；当前规则库还不能可靠解释这部分。")
        else:
            steps.append(f"把各个声音连起来，读出 {word}。")
        return steps

    def _spelling_steps(
        self,
        word: str,
        matches: List[Dict[str, Any]],
        unknown_parts: List[Dict[str, Any]],
    ) -> List[str]:
        steps = ["把单词慢慢说出来，数清声音，再为每个声音写出对应字母组合。"]
        for match in matches:
            if match["rule_type"] == "tricky-word":
                steps.append(f"把 {word} 当作心形词学习：读一遍、逐字母说一遍、遮住、默写、再检查。")
                continue
            spelling = match["grapheme"] if "_" in match["grapheme"] else match["text"]
            steps.append(f"在 {word} 中听到 {match['phoneme']} 时，要写成 {spelling}。")
        if unknown_parts:
            steps.append("保留无法解释的字母，下一轮由老师补充缺失规则。")
        return steps
