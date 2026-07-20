# -*- coding: utf-8 -*-
"""Read-only dashboard, progress, and pronunciation projections."""

from datetime import date, datetime, timedelta
from typing import Any, Dict, List

from sqlalchemy import and_
from sqlalchemy.orm import Session

from ..models.phonics import (
    PhonicsCertificationEvidence,
    PhonicsDailyActivity,
    PhonicsProgress,
    PhonicsRule,
)
from .phonics_foundation import PhonicsFoundationService
from .phonics_progress import PhonicsProgressReader
from .phonics_pronunciation import PhonicsPronunciationService
from .phonics_word_selector import PhonicsWordSelector


class PhonicsDashboardProjector:
    """Compose persisted learning evidence into route-facing read models."""

    def __init__(self, db: Session, progress_reader: PhonicsProgressReader):
        self.db = db
        self.progress_reader = progress_reader

    def pronunciation_summary(self, user_id: int) -> Dict[str, Any]:
        return PhonicsPronunciationService(self.db).summary(user_id)

    def dashboard(self, user_id: int, daily_goal: int = 10) -> Dict[str, Any]:
        foundation = PhonicsFoundationService(self.db).get_status(user_id)
        total_rules = self.db.query(PhonicsRule).count()
        progress_rows = (
            self.db.query(PhonicsProgress)
            .filter(PhonicsProgress.user_id == user_id)
            .all()
        )
        learned_rule_ids = {row.rule_id for row in progress_rows}
        evidence_rows = self.progress_reader.skill_evidence(user_id)["rules"]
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
            .filter(
                PhonicsRule.is_active == True,
                ~PhonicsRule.id.in_(secure_ids or {-1}),
            )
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
        recommendation = self.recommendation(needs_practice, due_reviews)
        weekly_report = self.weekly_report(user_id, progress_rows, evidence_rows)
        daily_plan = {
            "remaining": remaining,
            "status": "complete" if remaining == 0 else "in_progress",
            "focus": recommendation,
            "summary": "今天的目标已经完成，可以轻松读一遍喜欢的故事。"
            if remaining == 0
            else f"还剩 {remaining} 个小步骤。{recommendation}",
        }
        today_mission = {
            "title": "今天的 8 分钟任务" if remaining else "今天的任务完成了",
            "focus_grapheme": next_rule.grapheme if next_rule else "复习",
            "focus_sound": next_rule.phoneme if next_rule else "",
            "steps": [
                "复习 2 个旧音",
                "拼读和拼写",
                "读一则微故事",
                "说出故事意思",
            ],
            "reward": "完成后为单词花园点亮一片叶子",
        }
        if not foundation["is_complete"] and foundation["next_item"]:
            intro = foundation["next_item"]
            has_word_chain = bool(intro["quick_blend"])
            remaining_sounds = (
                foundation["total_count"] - foundation["completed_count"]
            )
            recommendation = (
                f"先听清起步音 {intro['grapheme']}，再进入拼词课。"
            )
            daily_plan = {
                "remaining": remaining,
                "foundation_remaining": remaining_sounds,
                "status": "foundation",
                "focus": recommendation,
                "summary": (
                    f"还剩 {remaining_sounds} 个起步音；今天先学清楚一个就很好。"
                ),
            }
            today_mission = {
                "title": f"今天先学起步音 {intro['grapheme']}",
                "focus_grapheme": intro["grapheme"],
                "focus_sound": intro["phoneme"],
                "steps": (
                    [
                        "听真人示范音",
                        "看老师拼一个词",
                        "动手换/摆一个音",
                        "开麦跟读 3 次",
                        "完成这个音",
                    ]
                    if has_word_chain
                    else [
                        "听真人示范音",
                        "听一个例词",
                        "开麦跟读 3 次",
                        "完成这个音",
                    ]
                ),
                "reward": (
                    "亲手换一个音，马上看见单词怎样变化"
                    if has_word_chain
                    else "听清一个音，就为拼词打下一块地基"
                ),
            }
            weekly_report = {
                **weekly_report,
                "needs_help": (
                    f"当前先把 {intro['grapheme']} 的声音 {intro['phoneme']} 听清并读短。"
                ),
                "home_activity": (
                    f"2 分钟家庭活动：听 {intro['quick_blend']['word']}，"
                    "用纸片摆出每个声音，再跟读 3 次。"
                    if has_word_chain
                    else f"2 分钟家庭活动：先听 {intro['grapheme']} 的真人示范，"
                    f"再跟读例词 {intro['anchor_word']} 3 次；这一步不考背单词。"
                ),
            }
        return {
            "total_rules": total_rules,
            "learned_rules": len(learned_rule_ids),
            "mastered_rules": len(certified_rules),
            "due_reviews": len(due_reviews),
            "needs_practice": len(needs_practice),
            "current_unit": current_unit,
            "recent_accuracy": self.recent_accuracy(progress_rows),
            "recommendation": recommendation,
            "daily_goal": daily_goal,
            "completed_today": completed_today,
            "streak_days": self.study_streak(user_id),
            "pronunciation": self.pronunciation_summary(user_id),
            "daily_plan": daily_plan,
            "today_mission": today_mission,
            "weekly_report": weekly_report,
            "foundation": {
                "completed_count": foundation["completed_count"],
                "total_count": foundation["total_count"],
                "is_complete": foundation["is_complete"],
            },
        }

    def progress(
        self,
        user_id: int,
        curriculum_units: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        rows = (
            self.db.query(PhonicsProgress)
            .filter(PhonicsProgress.user_id == user_id)
            .all()
        )
        by_rule = {row.rule_id: row for row in rows}
        certification_by_rule = {
            item["rule_id"]: item
            for item in self.progress_reader.skill_evidence(user_id)["rules"]
        }
        unit_progress = []
        for unit in curriculum_units:
            counts = {
                "new": 0,
                "learning": 0,
                "reviewing": 0,
                "mastered": 0,
                "needs_practice": 0,
            }
            for rule in unit["rules"]:
                row = by_rule.get(rule["id"])
                if not row:
                    counts["new"] += 1
                else:
                    certified = certification_by_rule[rule["id"]]["is_secure"]
                    level = (
                        "mastered"
                        if certified
                        else "learning"
                        if row.mastery_level == "mastered"
                        else row.mastery_level
                    )
                    counts[level] = counts.get(level, 0) + 1
                    if row.needs_practice:
                        counts["needs_practice"] += 1
            unit_progress.append(
                {
                    "slug": unit["slug"],
                    "title": unit["title"],
                    "counts": counts,
                }
            )
        return {
            "units": unit_progress,
            "dashboard": self.dashboard(user_id),
        }

    def study_streak(self, user_id: int) -> int:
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

    def weekly_report(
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
        certification_rows = (
            self.db.query(PhonicsCertificationEvidence)
            .filter(PhonicsCertificationEvidence.user_id == user_id)
            .all()
        )
        independent_words = len(
            {
                word_id
                for row in certification_rows
                for word_id in self.progress_reader.word_id_set(
                    row.distinct_word_ids
                )
            }
        )
        week_start_time = datetime.combine(week_start, datetime.min.time())
        attempted_rule_ids = {
            row.rule_id
            for row in progress_rows
            if row.last_studied and row.last_studied >= week_start_time
        }
        attempted_rules = (
            self.db.query(PhonicsRule)
            .filter(PhonicsRule.id.in_(attempted_rule_ids))
            .order_by(PhonicsRule.lesson_order)
            .all()
            if attempted_rule_ids
            else []
        )
        focus_progress = next(
            (row for row in progress_rows if row.needs_practice),
            next(
                (
                    row
                    for row in progress_rows
                    if row.next_review and row.next_review <= datetime.now()
                ),
                None,
            ),
        )
        focus_rule = (
            self.db.query(PhonicsRule)
            .filter(PhonicsRule.id == focus_progress.rule_id)
            .first()
            if focus_progress
            else None
        )
        if not focus_rule:
            secure_rule_ids = {item["rule_id"] for item in secure}
            focus_rule = next(
                (
                    rule
                    for rule in self.db.query(PhonicsRule)
                    .order_by(PhonicsRule.lesson_order)
                    .all()
                    if rule.id not in secure_rule_ids
                ),
                None,
            )
        can_do = []
        if secure:
            secure_rule = (
                self.db.query(PhonicsRule)
                .filter(PhonicsRule.id == secure[-1]["rule_id"])
                .first()
            )
            if secure_rule:
                can_do.append(
                    f"已通过 {secure_rule.grapheme} 的读词、拼写和跨天复测"
                )
        if attempted_rules:
            can_do.append(f"本周主动练习了 {len(attempted_rules)} 个声音规则")
        if not can_do:
            can_do.append("正在建立听音、拆音和合音的起步习惯")
        if focus_rule and focus_rule.words:
            examples = "、".join(
                word.word
                for word in PhonicsWordSelector.ordered_practice_words(
                    focus_rule
                )[:2]
            )
            home_activity = (
                f"2 分钟家庭活动：读 {examples}，每个词先点音块，再滑着合起来。"
            )
            needs_help = (
                f"下一步重点：{focus_rule.grapheme} 在词中的声音 {focus_rule.phoneme}。"
            )
        else:
            home_activity = (
                "2 分钟家庭活动：找家里两个英文物品名，拍手数一数声音。"
            )
            needs_help = "继续用短课保持读词和拼写的双向练习。"
        return {
            "period": f"{week_start.isoformat()} 至 {date.today().isoformat()}",
            "learning_days": len(activities),
            "attempts": attempts,
            "accuracy_rate": round(correct / attempts * 100, 1)
            if attempts
            else 0.0,
            "secure_rules": len(secure),
            "independent_words": independent_words,
            "can_do": can_do,
            "needs_help": needs_help,
            "home_activity": home_activity,
        }

    @staticmethod
    def recent_accuracy(rows: List[PhonicsProgress]) -> float:
        attempts = sum(row.total_attempts for row in rows)
        if attempts == 0:
            return 0.0
        correct = sum(row.correct_count for row in rows)
        return round(correct / attempts * 100, 1)

    @staticmethod
    def recommendation(
        needs_practice: List[PhonicsProgress],
        due_reviews: List[PhonicsProgress],
    ) -> str:
        if needs_practice:
            return "先复习薄弱字母组合，再学习新规则。"
        if due_reviews:
            return "开始复习课，巩固已经学过的规则。"
        return "按老师安排开始下一轮自然拼读学习。"
