"""Build learner-facing phonics lesson items and focused feedback."""

import copy
import re
from typing import Any, Dict, List, Optional, Sequence, Set

from sqlalchemy.orm import Session, joinedload

from ..data.phonics_hints import sound_hint_for
from ..data.phonics_stories import select_story
from ..models.phonics import PhonicsRule, PhonicsWord
from .phonics_analysis import PhonicsWordAnalyzer, segment_role, word_ipa


class PhonicsLessonBuilder:
    """Project reviewed curriculum data into one interactive teaching item."""

    def __init__(self, db: Session, analyzer: PhonicsWordAnalyzer):
        self.db = db
        self.analyzer = analyzer
        self._rules_by_id: Dict[int, PhonicsRule] = {}
        self._words_by_id: Dict[int, PhonicsWord] = {}
        self._choice_rules: Optional[List[PhonicsRule]] = None
        self._choice_words_by_rule_id: Dict[int, List[PhonicsWord]] = {}
        self._loaded_choice_word_rule_ids: Set[int] = set()

    def prepare(
        self,
        words: Sequence[PhonicsWord],
        include_decoding_choices: bool = False,
    ) -> "PhonicsLessonBuilder":
        """Batch the reference data needed to build one lesson."""

        prepared_words = list(words)
        self._words_by_id.update({word.id: word for word in prepared_words})
        target_rule_ids = {word.rule_id for word in prepared_words}
        if include_decoding_choices:
            self._load_choice_rules()
        self._load_missing_rules(target_rule_ids)
        if include_decoding_choices:
            choice_rule_ids = {
                rule.id
                for word in prepared_words
                for rule in self._select_choice_rules(self.rule_for_word(word))
            }
            self._load_choice_words(choice_rule_ids)
        return self

    def rule_for_word(self, word: PhonicsWord) -> PhonicsRule:
        """Resolve a word's rule from the lesson cache, with legacy fallback."""

        rule = self._rules_by_id.get(word.rule_id)
        if rule is None:
            rule = word.rule
            self._rules_by_id[rule.id] = rule
        return rule

    @staticmethod
    def needs_decoding_choice_upgrade(items: Sequence[Dict[str, Any]]) -> bool:
        return any(
            item.get("prompt_type") == "decoding" and not item.get("answer_choices")
            for item in items
        )

    def upgrade_missing_decoding_choices(self, items: List[Dict[str, Any]]) -> bool:
        """Upgrade legacy decoding items with one batched reference-data read."""

        pending_items = [
            item
            for item in items
            if item.get("prompt_type") == "decoding" and not item.get("answer_choices")
        ]
        if not pending_items:
            return False
        word_ids = {item["word_id"] for item in pending_items}
        words = (
            self.db.query(PhonicsWord)
            .options(joinedload(PhonicsWord.rule))
            .filter(PhonicsWord.id.in_(word_ids))
            .all()
        )
        for word in words:
            self._words_by_id[word.id] = word
            self._rules_by_id[word.rule.id] = word.rule
        if not words:
            return False
        self.prepare(words, include_decoding_choices=True)
        upgraded = False
        for item in pending_items:
            word = self._words_by_id.get(item["word_id"])
            if word is None:
                continue
            item["answer_choices"] = self.build_decoding_choices(word)
            upgraded = True
        return upgraded

    def _load_missing_rules(self, rule_ids: Set[int]) -> None:
        missing_rule_ids = rule_ids.difference(self._rules_by_id)
        if not missing_rule_ids:
            return
        rules = (
            self.db.query(PhonicsRule)
            .filter(PhonicsRule.id.in_(missing_rule_ids))
            .all()
        )
        self._rules_by_id.update({rule.id: rule for rule in rules})

    def _load_choice_rules(self) -> None:
        if self._choice_rules is not None:
            return
        self._choice_rules = (
            self.db.query(PhonicsRule)
            .join(PhonicsRule.words)
            .filter(PhonicsRule.is_active.is_(True))
            .distinct()
            .all()
        )
        self._rules_by_id.update({rule.id: rule for rule in self._choice_rules})

    def _select_choice_rules(self, target_rule: PhonicsRule) -> List[PhonicsRule]:
        self._load_choice_rules()
        candidates = sorted(
            (
                candidate
                for candidate in self._choice_rules or []
                if candidate.id != target_rule.id
                and candidate.phoneme != target_rule.phoneme
            ),
            key=lambda candidate: (
                candidate.rule_type != target_rule.rule_type,
                abs(candidate.lesson_order - target_rule.lesson_order),
                candidate.id,
            ),
        )
        selected_rules = [target_rule]
        seen_phonemes = {target_rule.phoneme}
        for candidate in candidates:
            if candidate.phoneme in seen_phonemes:
                continue
            selected_rules.append(candidate)
            seen_phonemes.add(candidate.phoneme)
            if len(selected_rules) == 3:
                break
        if len(selected_rules) != 3:
            raise ValueError("Not enough distinct phonics sounds for decoding choices")
        return selected_rules

    def _load_choice_words(self, rule_ids: Set[int]) -> None:
        pending_rule_ids = rule_ids.difference(self._loaded_choice_word_rule_ids)
        if not pending_rule_ids:
            return
        words = (
            self.db.query(PhonicsWord)
            .filter(PhonicsWord.rule_id.in_(pending_rule_ids))
            .all()
        )
        for rule_id in pending_rule_ids:
            self._choice_words_by_rule_id.setdefault(rule_id, [])
        for word in words:
            self._words_by_id[word.id] = word
            self._choice_words_by_rule_id[word.rule_id].append(word)
        self._loaded_choice_word_rule_ids.update(pending_rule_ids)

    def build_item(
        self,
        word: PhonicsWord,
        prompt_type: str = "encoding",
        practice_kind: str = "practice",
        lesson_stage: str = "word_work",
    ) -> Dict[str, Any]:
        is_decoding = prompt_type == "decoding"
        if is_decoding:
            self.prepare([word], include_decoding_choices=True)
        rule = self.rule_for_word(word)
        grapheme_segments = word.grapheme_segments.split("|")
        phoneme_segments = word.phoneme_segments.split("|")
        sound_map = [
            {
                "grapheme": grapheme,
                "phoneme": phoneme,
                "sound_hint": sound_hint_for(phoneme),
                **segment_role(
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
            "word_ipa": word_ipa(phoneme_segments),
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
            item["answer_choices"] = self.build_decoding_choices(word)
        return item

    @staticmethod
    def lesson_stage(index: int, practice_kind: str) -> str:
        if practice_kind == "recall":
            return "warm_up"
        if practice_kind == "transfer":
            return "transfer"
        return "sound_build" if index <= 2 else "word_work"

    def build_story_item(self, focus_rule: PhonicsRule) -> Dict[str, Any]:
        story = copy.deepcopy(select_story(focus_rule.lesson_order, focus_rule.grapheme))
        heart_words = {word.lower() for word in story["heart_words"]}
        tokens = list(dict.fromkeys(
            token.lower()
            for sentence in story["sentences"]
            for token in re.findall(r"[A-Za-z']+", sentence)
        ))
        self.analyzer.prepare(tokens)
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
            analysis = self.analyzer.analyze(token)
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
            "answer_choices": [{"value": choice, "label": choice} for choice in story["choices"]],
            "practice_kind": "meaning",
            "lesson_stage": "story",
            "is_scaffolded": False,
            "used_hint_required": False,
            "story": story,
        }

    def build_decoding_choices(self, word: PhonicsWord) -> List[Dict[str, Any]]:
        self.prepare([word], include_decoding_choices=True)
        target_rule = self.rule_for_word(word)
        selected_rules = self._select_choice_rules(target_rule)

        choices = []
        for rule in selected_rules:
            anchor_words = sorted(
                self._choice_words_by_rule_id[rule.id],
                key=lambda item: (item.word == word.word, item.difficulty, item.id),
            )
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

    @staticmethod
    def normalize_answer(answer: str, prompt_type: str) -> str:
        normalized = (answer or "").strip().lower()
        if prompt_type == "decoding":
            return normalized.replace("/", "").replace(" ", "")
        if prompt_type == "encoding":
            return "".join(character for character in normalized if character.isalpha())
        return re.sub(r"\s+", "", normalized)

    def feedback(self, item: Dict[str, Any], answer: str, is_correct: bool) -> Dict[str, Any]:
        if is_correct:
            return {
                "category": "correct",
                "teacher_explanation": f"对了：{item['grapheme']} 在这个词里读 {item['phoneme']}。",
                "next_step": "点音块，再把整词滑着读一遍。",
                "focused_review": None,
                "focused_segment": None,
            }
        expected = item["expected_answer"]
        focused = self.focused_error_segment(item, answer)
        if item["prompt_type"] == "decoding":
            category = "wrong_sound"
        else:
            normalized_answer = self.normalize_answer(answer, "encoding")
            normalized_expected = self.normalize_answer(expected, "encoding")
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

    def focused_error_segment(self, item: Dict[str, Any], answer: str) -> Dict[str, Any]:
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
        expected = self.normalize_answer(item.get("expected_answer", ""), "encoding")
        actual = self.normalize_answer(answer, "encoding")
        mismatch = next(
            (index for index, pair in enumerate(zip(expected, actual)) if pair[0] != pair[1]),
            min(len(actual), max(0, len(expected) - 1)),
        )
        positions = self.analyzer.locate_grapheme_segments(expected, item.get("grapheme_segments") or [])
        if positions:
            for index, segment_positions in enumerate(positions):
                if mismatch in segment_positions and index < len(sound_map):
                    return sound_map[index]
        return target

    @staticmethod
    def story_feedback(item: Dict[str, Any], is_correct: bool) -> Dict[str, Any]:
        explanation = item["story"]["explanation"]
        return {
            "category": "correct" if is_correct else "meaning_check",
            "teacher_explanation": f"读懂了！{explanation}" if is_correct else f"再回故事找线索：{explanation}",
            "next_step": "用自己的话说一句故事发生了什么。",
            "focused_review": None,
            "focused_segment": None,
        }
