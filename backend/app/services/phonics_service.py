# -*- coding: utf-8 -*-
"""Teacher-guided phonics curriculum and study service."""

from datetime import date, datetime, timedelta
import copy
import json
import math
import re
from typing import Any, Dict, List, Optional, Tuple
import uuid
from weakref import WeakSet

from sqlalchemy import and_, case, func, or_
from sqlalchemy.orm import Session

from ..data.phonics_hints import (
    APPROXIMATION_NOTE,
    sound_hint_for,
    word_pronunciation_hint_for,
)
from ..data.phonics_seed import PHONICS_RULES, STARTER_PRACTICE_WORDS, UNIT_ORDER
from ..data.phonics_stories import select_story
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
SEEDED_DATABASE_BINDS: WeakSet = WeakSet()


STARTER_QUICK_BLENDS: Dict[str, Dict[str, Any]] = {
    "t": {"word": "sat", "meaning": "坐", "graphemes": ["s", "a", "t"], "phonemes": ["/s/", "/æ/", "/t/"]},
    "p": {
        "word": "pat", "meaning": "轻拍", "graphemes": ["p", "a", "t"], "phonemes": ["/p/", "/æ/", "/t/"],
        "base_word": "sat", "base_graphemes": ["s", "a", "t"], "base_phonemes": ["/s/", "/æ/", "/t/"], "changed_index": 0,
    },
    "i": {
        "word": "pit", "meaning": "小坑", "graphemes": ["p", "i", "t"], "phonemes": ["/p/", "/ɪ/", "/t/"],
        "base_word": "pat", "base_graphemes": ["p", "a", "t"], "base_phonemes": ["/p/", "/æ/", "/t/"], "changed_index": 1,
    },
    "n": {
        "word": "pin", "meaning": "别针", "graphemes": ["p", "i", "n"], "phonemes": ["/p/", "/ɪ/", "/n/"],
        "base_word": "pit", "base_graphemes": ["p", "i", "t"], "base_phonemes": ["/p/", "/ɪ/", "/t/"], "changed_index": 2,
    },
    "m": {
        "word": "mat", "meaning": "垫子", "graphemes": ["m", "a", "t"], "phonemes": ["/m/", "/æ/", "/t/"],
        "base_word": "pat", "base_graphemes": ["p", "a", "t"], "base_phonemes": ["/p/", "/æ/", "/t/"], "changed_index": 0,
    },
    "d": {
        "word": "mad", "meaning": "生气的", "graphemes": ["m", "a", "d"], "phonemes": ["/m/", "/æ/", "/d/"],
        "base_word": "mat", "base_graphemes": ["m", "a", "t"], "base_phonemes": ["/m/", "/æ/", "/t/"], "changed_index": 2,
    },
}


def _word_ipa(phonemes: List[str]) -> str:
    """Join reviewed sound units into a truthful whole-word IPA display."""
    spoken = [phoneme.strip("/") for phoneme in phonemes if phoneme and phoneme != "/∅/"]
    return f"/{''.join(spoken)}/"


class PhonicsService:
    """Service for curriculum, sessions, teacher feedback, and progress."""

    def __init__(self, db: Session):
        self.db = db

    def ensure_seed_data(self, force: bool = False) -> None:
        bind = self.db.get_bind()
        if not force and bind in SEEDED_DATABASE_BINDS:
            return
        Base.metadata.create_all(bind=bind)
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
        SEEDED_DATABASE_BINDS.add(bind)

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
        normalized = re.sub(r"[^a-z]", "", (word or "").strip().lower())
        if not normalized:
            raise ValueError("Word is required")

        rules = self.db.query(PhonicsRule).filter(PhonicsRule.is_active == True).order_by(PhonicsRule.lesson_order).all()
        combined_matches = self._known_word_matches(normalized, rules)
        unknown_parts = []
        used_curated_word_map = combined_matches is not None

        if combined_matches is None:
            candidates = self._analysis_candidates(rules)
            phonemes_by_token: Dict[str, List[str]] = {}
            for token, _, rule in candidates:
                phonemes_by_token.setdefault(token, [])
                if rule.phoneme not in phonemes_by_token[token]:
                    phonemes_by_token[token].append(rule.phoneme)
            split_matches = self._split_digraph_matches(normalized, rules)
            matches = []
            position = 0
            while position < len(normalized):
                match = self._match_at(normalized, position, candidates)
                if match:
                    rule, grapheme, matched_text = match
                    matches.append(self._analysis_match(rule, grapheme, matched_text, position, position + len(matched_text)))
                    position += len(matched_text)
                    continue
                position += 1

            split_vowel_positions = {
                split_position
                for split_match in split_matches
                for split_position in split_match["positions"]
            }
            matches = [
                match
                for match in matches
                if not set(range(match["start"], match["end"])) & split_vowel_positions
            ]
            combined_matches = sorted(matches + split_matches, key=lambda item: (item["start"], -len(item["text"])))
            for match in combined_matches:
                match["possible_phonemes"] = phonemes_by_token.get(match["text"], [match["phoneme"]])
        covered_positions = {
            covered
            for match in combined_matches
            for covered in match.get("positions", range(match["start"], match["end"]))
        }
        unknown_parts = [
            {"text": normalized[position], "start": position, "end": position + 1}
            for position in range(len(normalized))
            if position not in covered_positions
        ]
        coverage_percent = round(len(covered_positions) / len(normalized) * 100, 1)
        is_tricky = any(match["rule_type"] == "tricky-word" for match in combined_matches)
        has_ambiguity = any(len(match["possible_phonemes"]) > 1 for match in combined_matches)
        syllable_count = self._syllable_count_hint(normalized, combined_matches)
        spoken_phonemes = [match["phoneme"] for match in combined_matches if match["phoneme"] != "/∅/"]
        return {
            "word": normalized,
            "matches": combined_matches,
            "unknown_parts": unknown_parts,
            "coverage_percent": coverage_percent,
            "is_tricky": is_tricky,
            "confidence": "tricky" if is_tricky else "review" if has_ambiguity or unknown_parts or not used_curated_word_map else "high",
            "analysis_source": "curated-course-word" if used_curated_word_map else "rule-heuristic",
            "pronunciation_hint": word_pronunciation_hint_for(normalized),
            "approximation_note": APPROXIMATION_NOTE,
            "word_ipa": _word_ipa(spoken_phonemes) if not unknown_parts else None,
            "blend_text": f"{' · '.join(spoken_phonemes)} → {normalized}",
            "syllable_count_hint": syllable_count,
            "syllable_steps": [
                f"拍一拍：这个词约有 {syllable_count} 个发音节拍；每个音节只找一个元音核。",
            ],
            "teacher_steps": self._teacher_steps(normalized, combined_matches, unknown_parts),
            "spelling_steps": self._spelling_steps(normalized, combined_matches, unknown_parts),
        }

    def start_session(
        self,
        user_id: int,
        session_type: str = "adaptive",
        target_count: int = 10,
        learner_stage: str = "auto",
        self_report: Optional[str] = None,
    ) -> Dict[str, Any]:
        self.ensure_seed_data()
        if session_type == "diagnostic":
            words = self._select_diagnostic_words(target_count, learner_stage)
            selections = [(word, "diagnostic") for word in words]
        elif session_type == "teacher":
            selections = self._select_teacher_words(user_id, target_count)
            words = [word for word, _ in selections]
        else:
            words = self._select_words(user_id, session_type, target_count)
            selections = [(word, "recall" if session_type == "review" else "practice") for word in words]
        if not words:
            raise ValueError("No phonics words available")
        session_id = str(uuid.uuid4())
        items = []
        for index, (word, practice_kind) in enumerate(selections):
            prompt_type = "decoding" if session_type in {"diagnostic", "teacher"} and index % 2 == 0 else "encoding"
            lesson_stage = self._lesson_stage(index, practice_kind)
            items.append(self._build_item(word, prompt_type, practice_kind, lesson_stage))
        if session_type == "teacher":
            focus_word = next((word for word, kind in selections if kind == "focus"), words[0])
            items.append(self._build_story_item(focus_word.rule))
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
            "teacher_message": "今天只做四件事：复习、拼词、读故事、说意思。",
            "progress": {"current": 1, "total": len(items), "correct": 0, "percentage": 0},
            "mode_counts": mode_counts,
            "sampled_units": sampled_units,
            "estimated_minutes": 8 if session_type == "teacher" else max(3, round(len(items) * 0.7)),
            "diagnostic_profile": {
                "learner_stage": learner_stage,
                "self_report": self_report,
            } if session_type == "diagnostic" else None,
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
        effective_hint = bool(used_hint or item.get("used_hint_required"))
        is_comprehension = item["prompt_type"] == "comprehension"
        if not is_comprehension:
            self._update_progress(
                user_id,
                item["rule_id"],
                item["word_id"],
                is_correct,
                used_hint=effective_hint,
                response_time=response_time,
            )
            self._record_skill_evidence(
                user_id,
                item["rule_id"],
                item["word_id"],
                item["prompt_type"],
                is_correct,
                effective_hint,
            )
        self._record_daily_activity(user_id, is_correct)
        feedback = self._story_feedback(item, is_correct) if is_comprehension else self._feedback(item, answer, is_correct)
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
            answer_record.update({
                "repair_id": repair_id,
                "repair_phase": "source_error" if starts_repair else repair_phase,
            })
        answers.append(answer_record)

        if repair_phase == "independent_check":
            if is_correct and not effective_hint:
                feedback["teacher_explanation"] = "这次换了一个词，也没有借助提示；你是自己把这个规则用出来的。"
                feedback["next_step"] = "这个错误通过了本课回访，稍后还会按复习节奏再见面。"
            elif is_correct:
                feedback["teacher_explanation"] = "这次答对了，但仍然借助了提示。"
                feedback["next_step"] = "先不算独立通过；下次会再用另一个词检查。"
            else:
                feedback["teacher_explanation"] = "换一个词、收起提示后，这个声音还没有稳定用出来。"
                feedback["next_step"] = "先不连续加题；系统会把这个规则放进下次优先复习。"

        if starts_repair:
            retry = copy.deepcopy(item)
            retry["is_scaffolded"] = True
            retry["used_hint_required"] = True
            retry["lesson_stage"] = "repair"
            retry["practice_kind"] = "repair"
            retry["repair_id"] = repair_id
            retry["repair_phase"] = "guided"
            retry["prompt"] = f"只修这一个音块：{feedback['focused_segment']['grapheme']}。再试一次。"
            items.insert(row.current_index + 1, retry)

            has_exit_check = any(
                candidate.get("repair_id") == repair_id
                and candidate.get("repair_phase") == "independent_check"
                for candidate in items
            )
            if not has_exit_check:
                exit_check = self._build_repair_exit_check(item, items, repair_id)
                if exit_check:
                    # Keep the immediate, supported retry next.  The no-hint,
                    # different-word check belongs at the end of the lesson so
                    # guided performance is not mistaken for transfer.
                    items.append(exit_check)
            row.items_json = json.dumps(items, ensure_ascii=False)
        if is_correct:
            row.correct_count += 1
        row.current_index += 1
        row.answers_json = json.dumps(answers, ensure_ascii=False)
        if row.current_index >= len(items):
            summary = self._build_session_summary(items, answers, row.correct_count, feedback)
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
        foundation = self.get_foundation_status(user_id)
        total_rules = self.db.query(PhonicsRule).count()
        progress_rows = self.db.query(PhonicsProgress).filter(PhonicsProgress.user_id == user_id).all()
        learned_rule_ids = {row.rule_id for row in progress_rows}
        evidence_rows = self.get_skill_evidence(user_id)["rules"]
        certified_rules = [item for item in evidence_rows if item["is_secure"]]
        needs_practice = [row for row in progress_rows if row.needs_practice]
        due_reviews = [
            row
            for row in progress_rows
            if row.next_review is not None and row.next_review <= datetime.now()
        ]
        secure_ids = {item["rule_id"] for item in certified_rules}
        current_unit = "consonants-1"
        next_rule = (
            self.db.query(PhonicsRule)
            .filter(PhonicsRule.is_active == True, ~PhonicsRule.id.in_(secure_ids or {-1}))
            .order_by(PhonicsRule.lesson_order)
            .first()
        )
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
        weekly_report = self._weekly_report(user_id, progress_rows, evidence_rows)
        daily_plan = {
            "remaining": remaining,
            "status": "complete" if remaining == 0 else "in_progress",
            "focus": recommendation,
            "summary": "今天的目标已经完成，可以轻松读一遍喜欢的故事。"
            if remaining == 0 else f"还剩 {remaining} 个小步骤。{recommendation}",
        }
        today_mission = {
            "title": "今天的 8 分钟任务" if remaining else "今天的任务完成了",
            "focus_grapheme": next_rule.grapheme if next_rule else "复习",
            "focus_sound": next_rule.phoneme if next_rule else "",
            "steps": ["复习 2 个旧音", "拼读和拼写", "读一则微故事", "说出故事意思"],
            "reward": "完成后为单词花园点亮一片叶子",
        }
        if not foundation["is_complete"] and foundation["next_item"]:
            intro = foundation["next_item"]
            has_word_chain = bool(intro["quick_blend"])
            remaining_sounds = foundation["total_count"] - foundation["completed_count"]
            recommendation = f"先听清起步音 {intro['grapheme']}，再进入拼词课。"
            daily_plan = {
                "remaining": remaining,
                "foundation_remaining": remaining_sounds,
                "status": "foundation",
                "focus": recommendation,
                "summary": f"还剩 {remaining_sounds} 个起步音；今天先学清楚一个就很好。",
            }
            today_mission = {
                "title": f"今天先学起步音 {intro['grapheme']}",
                "focus_grapheme": intro["grapheme"],
                "focus_sound": intro["phoneme"],
                "steps": (
                    ["听真人示范音", "看老师拼一个词", "动手换/摆一个音", "开麦跟读 3 次", "完成这个音"]
                    if has_word_chain
                    else ["听真人示范音", "听一个例词", "开麦跟读 3 次", "完成这个音"]
                ),
                "reward": "亲手换一个音，马上看见单词怎样变化" if has_word_chain else "听清一个音，就为拼词打下一块地基",
            }
            weekly_report = {
                **weekly_report,
                "needs_help": f"当前先把 {intro['grapheme']} 的声音 {intro['phoneme']} 听清并读短。",
                "home_activity": (
                    f"2 分钟家庭活动：听 {intro['quick_blend']['word']}，用纸片摆出每个声音，再跟读 3 次。"
                    if has_word_chain
                    else f"2 分钟家庭活动：先听 {intro['grapheme']} 的真人示范，再跟读例词 "
                    f"{intro['anchor_word']} 3 次；这一步不考背单词。"
                ),
            }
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
            "daily_plan": daily_plan,
            "today_mission": today_mission,
            "weekly_report": weekly_report,
            "foundation": {
                "completed_count": foundation["completed_count"],
                "total_count": foundation["total_count"],
                "is_complete": foundation["is_complete"],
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
            quick_blend_data = STARTER_QUICK_BLENDS.get(rule.grapheme)
            quick_blend = None
            if quick_blend_data:
                changed_index = quick_blend_data.get("changed_index")
                word_chain = None
                if changed_index is not None:
                    word_chain = {
                        "from_word": quick_blend_data["base_word"],
                        "from_grapheme_segments": quick_blend_data["base_graphemes"],
                        "from_phoneme_segments": quick_blend_data["base_phonemes"],
                        "changed_index": changed_index,
                        "before_grapheme": quick_blend_data["base_graphemes"][changed_index],
                        "before_phoneme": quick_blend_data["base_phonemes"][changed_index],
                        "after_grapheme": quick_blend_data["graphemes"][changed_index],
                        "after_phoneme": quick_blend_data["phonemes"][changed_index],
                    }
                quick_blend = {
                    "word": quick_blend_data["word"],
                    "meaning": quick_blend_data["meaning"],
                    "grapheme_segments": quick_blend_data["graphemes"],
                    "phoneme_segments": quick_blend_data["phonemes"],
                    "word_ipa": _word_ipa(quick_blend_data["phonemes"]),
                    "word_chain": word_chain,
                    "sound_map": [
                        {
                            "grapheme": grapheme,
                            "phoneme": phoneme,
                            "sound_hint": sound_hint_for(phoneme),
                            **self._segment_role(grapheme, phoneme),
                        }
                        for grapheme, phoneme in zip(
                            quick_blend_data["graphemes"],
                            quick_blend_data["phonemes"],
                        )
                    ],
                }
            items.append({
                "rule_id": rule.id,
                "grapheme": rule.grapheme,
                "phoneme": rule.phoneme,
                "sound_hint": audio["sound_hint"],
                "sound_audio_urls": audio["sound_audio_urls"],
                "sound_playback_kind": audio["sound_playback_kind"],
                "anchor_word": anchor.word,
                "anchor_meaning": anchor.meaning,
                "quick_blend": quick_blend,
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
        blend_completed: bool = False,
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
        if rule.grapheme in STARTER_QUICK_BLENDS and not blend_completed and not (row and row.completed_at):
            raise ValueError("必须先完成一次动手拼词或单音替换")
        if not row:
            row = PhonicsIntroductionProgress(user_id=user_id, rule_id=rule_id)
            self.db.add(row)
        row.heard_count = max(row.heard_count or 0, heard_count)
        row.repetition_count = max(row.repetition_count or 0, repetition_count)
        row.completed_at = row.completed_at or datetime.now()
        self.db.commit()
        return self.get_foundation_status(user_id)

    def _select_diagnostic_words(self, target_count: int, learner_stage: str = "auto") -> List[PhonicsWord]:
        rules = self.db.query(PhonicsRule).filter(PhonicsRule.is_active == True).order_by(PhonicsRule.lesson_order).all()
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
        indexes = [round(index * (len(pool) - 1) / max(1, target_count - 1)) for index in range(target_count)]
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

    def _select_teacher_words(self, user_id: int, target_count: int) -> List[Tuple[PhonicsWord, str]]:
        path = self.get_learning_path(user_id)
        rule_id = path["teacher_plan"]["rule_id"]
        rule = self.db.query(PhonicsRule).filter(PhonicsRule.id == rule_id).first()
        if not rule or not rule.words:
            return [(word, "recall") for word in self._select_words(user_id, "review", target_count)]

        if target_count == 1:
            return [(self._ordered_practice_words(rule)[0], "focus")]
        focus_count = min(target_count, max(1, math.ceil(target_count * 0.6)))
        recall_count = min(target_count - focus_count, max(1, round(target_count * 0.2)))
        transfer_count = target_count - focus_count - recall_count

        focus_words = self._ordered_practice_words(rule)
        selections: List[Tuple[PhonicsWord, str]] = [
            (focus_words[index % len(focus_words)], "focus")
            for index in range(focus_count)
        ]

        recall_pool = []
        if rule.lesson_order <= 8:
            recall_pool = self._starter_recall_pool(rule.id)
        else:
            priority_rows = (
                self.db.query(PhonicsProgress)
                .filter(
                    PhonicsProgress.user_id == user_id,
                    PhonicsProgress.word_id.isnot(None),
                    or_(PhonicsProgress.needs_practice == True, PhonicsProgress.next_review <= datetime.now()),
                )
                .order_by(PhonicsProgress.needs_practice.desc(), PhonicsProgress.next_review.asc())
                .all()
            )
            priority_ids = [row.word_id for row in priority_rows if row.word_id]
            if priority_ids:
                by_id = {word.id: word for word in self.db.query(PhonicsWord).filter(PhonicsWord.id.in_(priority_ids)).all()}
                recall_pool.extend(
                    by_id[word_id]
                    for word_id in priority_ids
                    if word_id in by_id and by_id[word_id].rule_id != rule.id
                )
            recall_pool.extend(
                self.db.query(PhonicsWord)
                .join(PhonicsRule)
                .filter(PhonicsRule.lesson_order <= rule.lesson_order, PhonicsRule.id != rule.id)
                .order_by(PhonicsRule.lesson_order.desc(), PhonicsWord.difficulty, PhonicsWord.id)
                .all()
            )
        if not recall_pool:
            recall_pool = focus_words
        selections.extend((recall_pool[index % len(recall_pool)], "recall") for index in range(recall_count))

        # Transfer means applying the *current, already introduced* code in a
        # different word.  Pulling words from later rules makes the learner
        # guess a code that has not been taught yet, so keep transfer inside
        # the focus rule and rotate beyond the first focus example when the
        # rule has enough words.
        selections.extend(
            (focus_words[(focus_count + index) % len(focus_words)], "transfer")
            for index in range(transfer_count)
        )

        # Place one recall first, then alternate focus and transfer so the child
        # cannot answer from a repeated position pattern.
        order_rank = {"recall": 0, "focus": 1, "transfer": 2}
        selections.sort(key=lambda item: (order_rank[item[1]], item[0].id))
        if len(selections) > 3:
            head = selections[:1]
            rest = selections[1:]
            rest = rest[::2] + rest[1::2]
            selections = head + rest
        return selections[:target_count]

    def _ordered_practice_words(self, rule: PhonicsRule) -> List[PhonicsWord]:
        """Prefer a reviewed cumulative word bank for the eight starter sounds."""

        words = list(rule.words)
        starter_order = STARTER_PRACTICE_WORDS.get(rule.grapheme) if rule.lesson_order <= 8 else None
        if not starter_order:
            return sorted(words, key=lambda word: (word.difficulty, word.id))
        by_word = {word.word: word for word in words}
        reviewed = [by_word[word] for word in starter_order if word in by_word]
        return reviewed or sorted(words, key=lambda word: (word.difficulty, word.id))

    def _starter_recall_pool(self, excluded_rule_id: int) -> List[PhonicsWord]:
        rules = (
            self.db.query(PhonicsRule)
            .filter(PhonicsRule.is_active == True, PhonicsRule.lesson_order <= 8, PhonicsRule.id != excluded_rule_id)
            .order_by(PhonicsRule.lesson_order.desc())
            .all()
        )
        words = []
        for rule in rules:
            words.extend(self._ordered_practice_words(rule))
        return words

    def get_active_session_items(self, session_id: str) -> List[Dict[str, Any]]:
        row = self.db.query(PhonicsStudySession).filter(
            and_(PhonicsStudySession.session_id == session_id, PhonicsStudySession.status == "active")
        ).first()
        if not row:
            raise ValueError("Session not found")
        return json.loads(row.items_json)

    def _build_repair_exit_check(
        self,
        source_item: Dict[str, Any],
        session_items: List[Dict[str, Any]],
        repair_id: str,
    ) -> Optional[Dict[str, Any]]:
        """Build one bounded, different-word check after supported correction."""

        rule = self.db.query(PhonicsRule).filter(PhonicsRule.id == source_item["rule_id"]).first()
        if not rule:
            return None
        candidates = [
            word
            for word in self._ordered_practice_words(rule)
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
        check = self._build_item(
            transfer_word,
            source_item["prompt_type"],
            "repair_check",
            "repair_check",
        )
        check.update({
            "repair_id": repair_id,
            "repair_phase": "independent_check",
            "repair_source_word": source_item["word"],
            "prompt": (
                f"提示已经收起。换一个词：在 {transfer_word.word} 中，"
                f"{rule.grapheme} 表示什么声音？"
                if source_item["prompt_type"] == "decoding"
                else "提示已经收起。听一个新词，把它完整拼写出来。"
            ),
        })
        return check

    def _build_session_summary(
        self,
        items: List[Dict[str, Any]],
        answers: List[Dict[str, Any]],
        correct_count: int,
        feedback: Dict[str, Any],
    ) -> Dict[str, Any]:
        independent_answers = [
            answer
            for answer in answers
            if answer.get("repair_phase") != "guided" and not answer.get("used_hint")
        ]
        independent_correct = sum(answer["is_correct"] for answer in independent_answers)
        source_answers = [
            answer
            for answer in answers
            if answer.get("repair_phase") == "source_error" and answer.get("repair_id")
        ]
        repair_ids = list(dict.fromkeys(answer["repair_id"] for answer in source_answers))
        check_answers = {
            answer["repair_id"]: answer
            for answer in answers
            if answer.get("repair_phase") == "independent_check" and answer.get("repair_id")
        }
        repaired_ids = {
            repair_id
            for repair_id, answer in check_answers.items()
            if answer["is_correct"] and not answer.get("used_hint")
        }
        repair_details = []
        for repair_id in repair_ids:
            sources = list(dict.fromkeys(
                answer["word"]
                for answer in source_answers
                if answer["repair_id"] == repair_id
            ))
            check = check_answers.get(repair_id)
            repair_details.append({
                "source_words": sources,
                "check_word": check["word"] if check else None,
                "status": "passed" if repair_id in repaired_ids else "needs_review",
            })

        unresolved = len(repair_ids) - len(repaired_ids)
        if unresolved:
            recommendations = [
                f"还有 {unresolved} 个声音规则没有通过换词独立回访；系统不会把提示后重做算成掌握，下次会优先复习。"
            ]
        elif repaired_ids:
            recommendations = [
                f"有 {len(repaired_ids)} 个错误在换词并撤掉提示后独立答对，稍后仍会按复习节奏再检查。"
            ]
        else:
            recommendations = [feedback["next_step"]]

        return {
            "total_items": len(items),
            "correct_answers": correct_count,
            "accuracy_rate": round(correct_count / len(items) * 100, 1),
            "independent_items": len(independent_answers),
            "independent_correct_answers": independent_correct,
            "independent_accuracy_rate": round(independent_correct / len(independent_answers) * 100, 1)
            if independent_answers else 0.0,
            "practiced_rules": list(dict.fromkeys(
                answer_item["grapheme"]
                for answer_item in items
                if answer_item["prompt_type"] in {"decoding", "encoding"}
            )),
            "recommendations": recommendations,
            "story_completed": any(answer_item["prompt_type"] == "comprehension" for answer_item in items),
            "guided_retries": sum(answer_item.get("is_scaffolded", False) for answer_item in items),
            "repair_attempted": len(repair_ids),
            "repair_checks_completed": len(check_answers),
            "repaired_errors": len(repaired_ids),
            "unresolved_errors": unresolved,
            "repair_details": repair_details,
        }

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

    def _build_item(
        self,
        word: PhonicsWord,
        prompt_type: str = "encoding",
        practice_kind: str = "practice",
        lesson_stage: str = "word_work",
    ) -> Dict[str, Any]:
        rule = word.rule
        is_decoding = prompt_type == "decoding"
        grapheme_segments = word.grapheme_segments.split("|")
        phoneme_segments = word.phoneme_segments.split("|")
        sound_map = [
            {
                "grapheme": grapheme,
                "phoneme": phoneme,
                "sound_hint": sound_hint_for(phoneme),
                **self._segment_role(
                    grapheme,
                    phoneme,
                    word.is_tricky,
                    rule.rule_type if grapheme == rule.grapheme and phoneme == rule.phoneme else None,
                ),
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
            "word_ipa": _word_ipa(phoneme_segments),
            "blend_text": f"{' '.join(phoneme_segments)} → {word.word}",
            "decoding_steps": word.decoding_steps.split("|"),
            "spelling_hint": word.spelling_hint,
            "prompt_type": prompt_type,
            "prompt": f"在 {word.word} 中，{rule.grapheme} 表示什么声音？" if is_decoding else "听单词发音，把它完整拼写出来。",
            "expected_answer": rule.phoneme if is_decoding else word.word,
            "practice_kind": practice_kind,
            "lesson_stage": lesson_stage,
            "is_scaffolded": False,
            "used_hint_required": False,
        }
        if is_decoding:
            item["answer_choices"] = self._build_decoding_choices(word)
        return item

    def _lesson_stage(self, index: int, practice_kind: str) -> str:
        if practice_kind == "recall":
            return "warm_up"
        if practice_kind == "transfer":
            return "transfer"
        return "sound_build" if index <= 2 else "word_work"

    def _build_story_item(self, focus_rule: PhonicsRule) -> Dict[str, Any]:
        story = copy.deepcopy(select_story(focus_rule.lesson_order, focus_rule.grapheme))
        heart_words = {word.lower() for word in story["heart_words"]}
        tokens = list(dict.fromkeys(
            token.lower()
            for sentence in story["sentences"]
            for token in re.findall(r"[A-Za-z']+", sentence)
        ))
        word_help = {}
        for token in tokens:
            if token in heart_words:
                word_help[token] = {
                    "word": token,
                    "is_heart_word": True,
                    "message": "这是本故事的心形词：先听整词，再把它当作一个整体记住。",
                    "sound_map": [],
                    "word_ipa": None,
                    "blend_text": token,
                }
                continue
            analysis = self.analyze_word(token)
            word_help[token] = {
                "word": token,
                "is_heart_word": analysis["is_tricky"],
                "message": "点着音块读，再滑起来。" if not analysis["is_tricky"] else "不规则部分先听整词记。",
                "sound_map": [
                    {
                        "grapheme": match["grapheme"],
                        "phoneme": match["phoneme"],
                        "sound_hint": match["sound_hint"],
                        "role": match["role"],
                        "role_label": match["role_label"],
                    }
                    for match in analysis["matches"]
                ],
                "word_ipa": analysis["word_ipa"],
                "blend_text": analysis["blend_text"],
            }
        story["word_help"] = word_help
        story["teacher_note"] = "先自己读；卡住时只点那个词。读完再回答意思。"
        return {
            "rule_id": focus_rule.id,
            "word_id": 0,
            "word": story["title"],
            "meaning": "可解码微故事",
            "grapheme": focus_rule.grapheme,
            "phoneme": focus_rule.phoneme,
            "rule_title": focus_rule.title,
            "rule_summary": "把今天练过的声音放进连贯文字里。",
            "teacher_tip": story["teacher_note"],
            "common_mistake": "不要急着看中文答案，先读故事。",
            "phoneme_segments": [],
            "grapheme_segments": [],
            "sound_map": [],
            "word_ipa": "",
            "blend_text": "",
            "decoding_steps": [],
            "spelling_hint": "",
            "prompt_type": "comprehension",
            "prompt": story["question"],
            "expected_answer": story["answer"],
            "answer_choices": [
                {"value": choice, "label": choice}
                for choice in story["choices"]
            ],
            "practice_kind": "meaning",
            "lesson_stage": "story",
            "is_scaffolded": False,
            "used_hint_required": False,
            "story": story,
        }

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

    def _segment_role(
        self,
        grapheme: str,
        phoneme: str,
        is_tricky: bool = False,
        rule_type: Optional[str] = None,
    ) -> Dict[str, str]:
        if is_tricky or rule_type == "tricky-word":
            return {"role": "irregular", "role_label": "不规则词"}
        if phoneme == "/∅/":
            return {"role": "silent", "role_label": "不发音字母"}
        letters = grapheme.replace("_", "")
        if rule_type == "word-ending" or letters in {"le", "tion", "sion", "ture", "ed", "ing"}:
            return {"role": "ending", "role_label": "固定词尾"}
        if rule_type in {"short-vowel", "long-vowel"}:
            return {"role": "vowel", "role_label": "元音"}
        if rule_type == "split-digraph" or "_" in grapheme:
            return {"role": "vowel-team", "role_label": "分离元音组合"}
        if rule_type in {"vowel-team", "vowel-team-alternative", "r-controlled"}:
            return {"role": "vowel-team", "role_label": "元音字母组合"}
        if rule_type and rule_type.startswith("consonant"):
            if len(letters) > 1:
                return {"role": "consonant-team", "role_label": "辅音字母组合"}
            return {"role": "consonant", "role_label": "辅音"}

        sound = phoneme.strip("/")
        has_vowel_sound = any(
            marker in sound
            for marker in ("æ", "ɛ", "ɪ", "ɑ", "ʌ", "ə", "ɔ", "ʊ", "ɝ", "ɚ", "i", "e", "a", "o", "u")
        )
        if has_vowel_sound:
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
        if prompt_type == "encoding":
            return "".join(character for character in normalized if character.isalpha())
        return re.sub(r"\s+", "", normalized)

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

    def _update_progress(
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

    def _weekly_report(
        self,
        user_id: int,
        progress_rows: List[PhonicsProgress],
        evidence_rows: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        week_start = date.today() - timedelta(days=6)
        activities = (
            self.db.query(PhonicsDailyActivity)
            .filter(
                PhonicsDailyActivity.user_id == user_id,
                PhonicsDailyActivity.activity_date >= week_start,
            )
            .order_by(PhonicsDailyActivity.activity_date)
            .all()
        )
        attempts = sum(row.attempts for row in activities)
        correct = sum(row.correct_answers for row in activities)
        secure = [item for item in evidence_rows if item["is_secure"]]
        certification_rows = self.db.query(PhonicsCertificationEvidence).filter(
            PhonicsCertificationEvidence.user_id == user_id
        ).all()
        independent_words = len({
            word_id
            for row in certification_rows
            for word_id in self._word_id_set(row.distinct_word_ids)
        })
        week_start_time = datetime.combine(week_start, datetime.min.time())
        attempted_rule_ids = {
            row.rule_id for row in progress_rows
            if row.last_studied and row.last_studied >= week_start_time
        }
        attempted_rules = (
            self.db.query(PhonicsRule)
            .filter(PhonicsRule.id.in_(attempted_rule_ids))
            .order_by(PhonicsRule.lesson_order)
            .all()
            if attempted_rule_ids else []
        )
        focus_progress = next(
            (row for row in progress_rows if row.needs_practice),
            next((row for row in progress_rows if row.next_review and row.next_review <= datetime.now()), None),
        )
        focus_rule = self.db.query(PhonicsRule).filter(PhonicsRule.id == focus_progress.rule_id).first() if focus_progress else None
        if not focus_rule:
            focus_rule = next(
                (rule for rule in self.db.query(PhonicsRule).order_by(PhonicsRule.lesson_order).all()
                 if rule.id not in {item["rule_id"] for item in secure}),
                None,
            )
        can_do = []
        if secure:
            secure_rule = self.db.query(PhonicsRule).filter(PhonicsRule.id == secure[-1]["rule_id"]).first()
            if secure_rule:
                can_do.append(f"已通过 {secure_rule.grapheme} 的读词、拼写和跨天复测")
        if attempted_rules:
            can_do.append(f"本周主动练习了 {len(attempted_rules)} 个声音规则")
        if not can_do:
            can_do.append("正在建立听音、拆音和合音的起步习惯")
        if focus_rule and focus_rule.words:
            examples = "、".join(word.word for word in self._ordered_practice_words(focus_rule)[:2])
            home_activity = f"2 分钟家庭活动：读 {examples}，每个词先点音块，再滑着合起来。"
            needs_help = f"下一步重点：{focus_rule.grapheme} 在词中的声音 {focus_rule.phoneme}。"
        else:
            home_activity = "2 分钟家庭活动：找家里两个英文物品名，拍手数一数声音。"
            needs_help = "继续用短课保持读词和拼写的双向练习。"
        return {
            "period": f"{week_start.isoformat()} 至 {date.today().isoformat()}",
            "learning_days": len(activities),
            "attempts": attempts,
            "accuracy_rate": round(correct / attempts * 100, 1) if attempts else 0.0,
            "secure_rules": len(secure),
            "independent_words": independent_words,
            "can_do": can_do,
            "needs_help": needs_help,
            "home_activity": home_activity,
        }

    def _feedback(self, item: Dict[str, Any], answer: str, is_correct: bool) -> Dict[str, Any]:
        if is_correct:
            return {
                "category": "correct",
                "teacher_explanation": f"对了：{item['grapheme']} 在这个词里读 {item['phoneme']}。",
                "next_step": "点音块，再把整词滑着读一遍。",
                "focused_review": None,
                "focused_segment": None,
            }
        expected = item["expected_answer"]
        focused = self._focused_error_segment(item, answer)
        if item["prompt_type"] == "decoding":
            category = "wrong_sound"
        else:
            normalized_answer = self._normalize_answer(answer, "encoding")
            normalized_expected = self._normalize_answer(expected, "encoding")
            if len(normalized_answer) < len(normalized_expected):
                category = "missing_sound"
            elif len(normalized_answer) > len(normalized_expected):
                category = "extra_sound"
            elif sorted(normalized_answer) == sorted(normalized_expected):
                category = "letter_order"
            else:
                category = "spelling_choice"
        return {
            "category": category,
            "teacher_explanation": f"先只修 {focused['grapheme']}：{focused['sound_hint']}",
            "next_step": f"点读 {focused['grapheme']}，再回到整个词试一次。",
            "focused_review": focused["grapheme"],
            "focused_segment": focused,
        }

    def _focused_error_segment(self, item: Dict[str, Any], answer: str) -> Dict[str, Any]:
        sound_map = item.get("sound_map") or []
        target = next(
            (segment for segment in sound_map if segment["grapheme"] == item.get("grapheme")),
            sound_map[0] if sound_map else {
                "grapheme": item.get("grapheme", "这个音块"),
                "phoneme": item.get("phoneme", ""),
                "sound_hint": sound_hint_for(item.get("phoneme", "")),
                "role": "unknown",
                "role_label": "发音块",
            },
        )
        if item.get("prompt_type") != "encoding" or not sound_map:
            return target
        expected = self._normalize_answer(item.get("expected_answer", ""), "encoding")
        actual = self._normalize_answer(answer, "encoding")
        mismatch = next(
            (index for index, pair in enumerate(zip(expected, actual)) if pair[0] != pair[1]),
            min(len(actual), max(0, len(expected) - 1)),
        )
        positions = self._locate_grapheme_segments(expected, item.get("grapheme_segments") or [])
        if positions:
            for index, segment_positions in enumerate(positions):
                if mismatch in segment_positions and index < len(sound_map):
                    return sound_map[index]
        return target

    def _story_feedback(self, item: Dict[str, Any], is_correct: bool) -> Dict[str, Any]:
        explanation = item["story"]["explanation"]
        return {
            "category": "correct" if is_correct else "meaning_check",
            "teacher_explanation": f"读懂了！{explanation}" if is_correct else f"再回故事找线索：{explanation}",
            "next_step": "用自己的话说一句故事发生了什么。",
            "focused_review": None,
            "focused_segment": None,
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

    def _known_word_matches(
        self,
        word: str,
        rules: List[PhonicsRule],
    ) -> Optional[List[Dict[str, Any]]]:
        rows = (
            self.db.query(PhonicsWord)
            .join(PhonicsRule)
            .filter(func.lower(PhonicsWord.word) == word, PhonicsRule.is_active == True)
            .order_by(PhonicsWord.is_tricky.desc(), PhonicsRule.lesson_order, PhonicsWord.id)
            .all()
        )
        if not rows:
            return None

        source = rows[0]
        graphemes = source.grapheme_segments.split("|")
        phonemes = source.phoneme_segments.split("|")
        positions = self._locate_grapheme_segments(word, graphemes)
        if positions is None:
            return None

        matches = []
        for grapheme, phoneme, segment_positions in zip(graphemes, phonemes, positions):
            matching_rules = [
                rule
                for rule in rules
                if phoneme == rule.phoneme
                and (
                    grapheme == rule.grapheme.lower()
                    or grapheme in rule.grapheme.lower().split("/")
                )
            ]
            rule = next((item for item in matching_rules if item.grapheme.lower() == grapheme), None)
            rule = rule or (matching_rules[0] if matching_rules else None)
            start = min(segment_positions)
            end = max(segment_positions) + 1
            text = grapheme.replace("_", "…") if "_" in grapheme else word[start:end]
            if rule:
                match = self._analysis_match(rule, grapheme, text, start, end)
            else:
                match = {
                    "rule_id": 0,
                    "grapheme": grapheme,
                    "text": text,
                    "phoneme": phoneme,
                    "rule_title": "课程词中的发音",
                    "rule_summary": "这个发音来自课程中已审核的整词拆分。",
                    "teacher_tip": "先按完整单词确认读音，再观察这个拼写单元。",
                    "rule_type": "contextual",
                    "sound_hint": sound_hint_for(phoneme),
                    **self._segment_role(grapheme, phoneme),
                    "start": start,
                    "end": end,
                }
            match["positions"] = segment_positions
            match["possible_phonemes"] = [phoneme]
            matches.append(match)
        return sorted(matches, key=lambda item: (item["start"], -len(item["positions"])))

    def _locate_grapheme_segments(
        self,
        word: str,
        graphemes: List[str],
    ) -> Optional[List[List[int]]]:
        assigned = [False] * len(word)
        positions: List[Optional[List[int]]] = [None] * len(graphemes)

        for index, grapheme in enumerate(graphemes):
            if "_" not in grapheme:
                continue
            first, last = grapheme.split("_", 1)
            first_start = word.find(first)
            last_start = word.rfind(last)
            if first_start < 0 or last_start <= first_start:
                return None
            located = list(range(first_start, first_start + len(first))) + list(range(last_start, last_start + len(last)))
            if any(assigned[position] for position in located):
                return None
            for position in located:
                assigned[position] = True
            positions[index] = located

        for index, grapheme in enumerate(graphemes):
            if positions[index] is not None:
                continue
            located = None
            for start in range(0, len(word) - len(grapheme) + 1):
                candidate = list(range(start, start + len(grapheme)))
                if word.startswith(grapheme, start) and not any(assigned[position] for position in candidate):
                    located = candidate
                    break
            if located is None:
                return None
            for position in located:
                assigned[position] = True
            positions[index] = located

        if not all(assigned):
            return None
        return [position for position in positions if position is not None]

    def _syllable_count_hint(self, word: str, matches: List[Dict[str, Any]]) -> int:
        vowel_groups = re.findall(r"[aeiou]+|(?<!^)[y]", word)
        count = len(vowel_groups)
        final_position = len(word) - 1
        final_e_is_silent_or_split = any(
            final_position in match.get("positions", range(match["start"], match["end"]))
            and (match["phoneme"] == "/∅/" or "_" in match["grapheme"])
            for match in matches
        )
        if word.endswith("e") and final_e_is_silent_or_split:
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
                if end == -1 or end != len(word) - 1 or end != start + len(first) + 1:
                    continue
                matches.append(self._analysis_match(rule, grapheme, f"{first}…{last}", start, end + 1))
                matches[-1]["positions"] = (
                    list(range(start, start + len(first)))
                    + list(range(end, end + len(last)))
                )
        return matches

    def _analysis_match(
        self,
        rule: PhonicsRule,
        grapheme: str,
        text: str,
        start: int,
        end: int,
    ) -> Dict[str, Any]:
        role = self._segment_role(grapheme, rule.phoneme, rule.rule_type == "tricky-word", rule.rule_type)
        return {
            "rule_id": rule.id,
            "grapheme": grapheme,
            "text": text,
            "phoneme": rule.phoneme,
            "sound_hint": sound_hint_for(rule.phoneme),
            "rule_title": rule.title,
            "rule_summary": rule.rule_summary,
            "teacher_tip": rule.teacher_tip,
            "rule_type": rule.rule_type,
            **role,
            "start": start,
            "end": end,
        }

    def _teacher_steps(
        self,
        word: str,
        matches: List[Dict[str, Any]],
        unknown_parts: List[Dict[str, Any]],
    ) -> List[str]:
        chunks = " · ".join(match["text"] for match in matches) or word
        spoken_count = sum(1 for match in matches if match["phoneme"] != "/∅/")
        review = ""
        if unknown_parts:
            unknown = "、".join(part["text"] for part in unknown_parts)
            review = f"；{unknown} 暂未确认，先听整词核对"
        return [
            f"看块：{chunks}。",
            f"说音：逐块点读，每块只说这个词里的一个声音；辅音后不加“呃”{review}。",
            f"连读：按顺序把 {spoken_count} 个声音滑在一起，读出 {word}。",
        ]

    def _spelling_steps(
        self,
        word: str,
        matches: List[Dict[str, Any]],
        unknown_parts: List[Dict[str, Any]],
    ) -> List[str]:
        spoken_count = sum(1 for match in matches if match["phoneme"] != "/∅/")
        chunks = " · ".join(match["grapheme"].replace("_", "…") for match in matches)
        check = "写完播放整词核对。"
        if unknown_parts:
            check = "未确认的字母先保留，写完播放整词并请老师核对。"
        return [
            "听词：先听完整单词，暂时不看拼写。",
            f"拆音：慢慢说 {word}，数清 {spoken_count} 个声音。",
            f"写块：{chunks}；{check}",
        ]
