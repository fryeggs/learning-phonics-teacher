"""Guided foundation-sound introductions, separate from mastery evidence."""

from datetime import datetime
from typing import Any, Dict

from sqlalchemy.orm import Session

from ..data.phonics_hints import sound_hint_for
from ..models.phonics import PhonicsIntroductionProgress, PhonicsRule
from .phonics_analysis import segment_role, word_ipa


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


class PhonicsFoundationService:
    """Read and persist guided exposure for the cumulative starter sounds."""

    def __init__(self, db: Session):
        self.db = db

    def get_status(self, user_id: int) -> Dict[str, Any]:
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
            quick_blend = self._quick_blend(quick_blend_data) if quick_blend_data else None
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

    def complete(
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
        return self.get_status(user_id)

    @staticmethod
    def _quick_blend(data: Dict[str, Any]) -> Dict[str, Any]:
        changed_index = data.get("changed_index")
        word_chain = None
        if changed_index is not None:
            word_chain = {
                "from_word": data["base_word"],
                "from_grapheme_segments": data["base_graphemes"],
                "from_phoneme_segments": data["base_phonemes"],
                "changed_index": changed_index,
                "before_grapheme": data["base_graphemes"][changed_index],
                "before_phoneme": data["base_phonemes"][changed_index],
                "after_grapheme": data["graphemes"][changed_index],
                "after_phoneme": data["phonemes"][changed_index],
            }
        return {
            "word": data["word"],
            "meaning": data["meaning"],
            "grapheme_segments": data["graphemes"],
            "phoneme_segments": data["phonemes"],
            "word_ipa": word_ipa(data["phonemes"]),
            "word_chain": word_chain,
            "sound_map": [
                {
                    "grapheme": grapheme,
                    "phoneme": phoneme,
                    "sound_hint": sound_hint_for(phoneme),
                    **segment_role(grapheme, phoneme),
                }
                for grapheme, phoneme in zip(data["graphemes"], data["phonemes"])
            ],
        }
