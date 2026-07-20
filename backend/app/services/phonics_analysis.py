# -*- coding: utf-8 -*-
"""Reusable word-analysis primitives for the phonics teacher."""

import re
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from sqlalchemy import func
from sqlalchemy.orm import Session

from ..data.phonics_hints import (
    APPROXIMATION_NOTE,
    sound_hint_for,
    word_pronunciation_hint_for,
)
from ..models.phonics import PhonicsRule, PhonicsWord


def word_ipa(phonemes: List[str]) -> str:
    """Join reviewed sound units into a truthful whole-word IPA display."""

    spoken = [phoneme.strip("/") for phoneme in phonemes if phoneme and phoneme != "/∅/"]
    return f"/{''.join(spoken)}/"


def segment_role(
    grapheme: str,
    phoneme: str,
    is_tricky: bool = False,
    rule_type: Optional[str] = None,
) -> Dict[str, str]:
    """Classify one sound unit for the shared semantic color system."""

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


class PhonicsWordAnalyzer:
    """Analyze known and unseen words without owning curriculum/session concerns."""

    def __init__(self, db: Session):
        self.db = db
        self._active_rules: Optional[List[PhonicsRule]] = None
        self._known_rows_by_word: Dict[str, List[PhonicsWord]] = {}
        self._prepared_known_words: Set[str] = set()

    def prepare(self, words: Sequence[str]) -> "PhonicsWordAnalyzer":
        """Batch reusable rule and curated-word reads for a group of words."""

        normalized_words = {
            normalized
            for word in words
            if (normalized := re.sub(r"[^a-z]", "", (word or "").strip().lower()))
        }
        if self._active_rules is None:
            self._active_rules = (
                self.db.query(PhonicsRule)
                .filter(PhonicsRule.is_active.is_(True))
                .order_by(PhonicsRule.lesson_order)
                .all()
            )
        pending_words = normalized_words.difference(self._prepared_known_words)
        if pending_words:
            rows = (
                self.db.query(PhonicsWord)
                .join(PhonicsRule)
                .filter(
                    func.lower(PhonicsWord.word).in_(pending_words),
                    PhonicsRule.is_active.is_(True),
                )
                .order_by(
                    func.lower(PhonicsWord.word),
                    PhonicsWord.is_tricky.desc(),
                    PhonicsRule.lesson_order,
                    PhonicsWord.id,
                )
                .all()
            )
            for word in pending_words:
                self._known_rows_by_word.setdefault(word, [])
            for row in rows:
                self._known_rows_by_word[row.word.lower()].append(row)
            self._prepared_known_words.update(pending_words)
        return self

    def analyze(self, word: str) -> Dict[str, Any]:
        normalized = re.sub(r"[^a-z]", "", (word or "").strip().lower())
        if not normalized:
            raise ValueError("Word is required")

        self.prepare([normalized])
        rules = self._active_rules or []
        combined_matches = self.known_word_matches(normalized, rules)
        used_curated_word_map = combined_matches is not None

        if combined_matches is None:
            candidates = self.analysis_candidates(rules)
            phonemes_by_token: Dict[str, List[str]] = {}
            for token, _, rule in candidates:
                phonemes_by_token.setdefault(token, [])
                if rule.phoneme not in phonemes_by_token[token]:
                    phonemes_by_token[token].append(rule.phoneme)
            split_matches = self.split_digraph_matches(normalized, rules)
            matches = []
            position = 0
            while position < len(normalized):
                match = self.match_at(normalized, position, candidates)
                if match:
                    rule, grapheme, matched_text = match
                    matches.append(
                        self.analysis_match(
                            rule,
                            grapheme,
                            matched_text,
                            position,
                            position + len(matched_text),
                        )
                    )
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
        syllable_count = self.syllable_count_hint(normalized, combined_matches)
        spoken_phonemes = [match["phoneme"] for match in combined_matches if match["phoneme"] != "/∅/"]
        pronunciation_hint = (
            word_pronunciation_hint_for(normalized, spoken_phonemes)
            if not unknown_parts
            else word_pronunciation_hint_for(normalized)
        )
        return {
            "word": normalized,
            "matches": combined_matches,
            "unknown_parts": unknown_parts,
            "coverage_percent": coverage_percent,
            "is_tricky": is_tricky,
            "confidence": "tricky" if is_tricky else "review" if has_ambiguity or unknown_parts or not used_curated_word_map else "high",
            "analysis_source": "curated-course-word" if used_curated_word_map else "rule-heuristic",
            "pronunciation_hint": pronunciation_hint,
            "approximation_note": APPROXIMATION_NOTE,
            "word_ipa": word_ipa(spoken_phonemes) if not unknown_parts else None,
            "blend_text": f"{' · '.join(spoken_phonemes)} → {normalized}",
            "syllable_count_hint": syllable_count,
            "syllable_steps": [
                f"拍一拍：这个词约有 {syllable_count} 个发音节拍；每个音节只找一个元音核。",
            ],
            "teacher_steps": self.teacher_steps(normalized, combined_matches, unknown_parts),
            "spelling_steps": self.spelling_steps(normalized, combined_matches, unknown_parts),
        }

    @staticmethod
    def analysis_candidates(rules: List[PhonicsRule]) -> List[Tuple[str, str, PhonicsRule]]:
        candidates = []
        for rule in rules:
            grapheme = rule.grapheme.lower()
            if grapheme.startswith("long-") or "_" in grapheme:
                continue
            for token in grapheme.split("/"):
                if token:
                    candidates.append((token, grapheme, rule))
        return sorted(candidates, key=lambda item: (-len(item[0]), item[2].lesson_order))

    def known_word_matches(
        self,
        word: str,
        rules: List[PhonicsRule],
    ) -> Optional[List[Dict[str, Any]]]:
        self.prepare([word])
        rows = self._known_rows_by_word.get(word, [])
        if not rows:
            return None

        source = rows[0]
        graphemes = source.grapheme_segments.split("|")
        phonemes = source.phoneme_segments.split("|")
        positions = self.locate_grapheme_segments(word, graphemes)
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
                match = self.analysis_match(rule, grapheme, text, start, end)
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
                    **segment_role(grapheme, phoneme),
                    "start": start,
                    "end": end,
                }
            match["positions"] = segment_positions
            match["possible_phonemes"] = [phoneme]
            matches.append(match)
        return sorted(matches, key=lambda item: (item["start"], -len(item["positions"])))

    @staticmethod
    def locate_grapheme_segments(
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

    @staticmethod
    def syllable_count_hint(word: str, matches: List[Dict[str, Any]]) -> int:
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

    @staticmethod
    def match_at(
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

    def split_digraph_matches(self, word: str, rules: List[PhonicsRule]) -> List[Dict[str, Any]]:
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
                matches.append(self.analysis_match(rule, grapheme, f"{first}…{last}", start, end + 1))
                matches[-1]["positions"] = (
                    list(range(start, start + len(first)))
                    + list(range(end, end + len(last)))
                )
        return matches

    @staticmethod
    def analysis_match(
        rule: PhonicsRule,
        grapheme: str,
        text: str,
        start: int,
        end: int,
    ) -> Dict[str, Any]:
        role = segment_role(grapheme, rule.phoneme, rule.rule_type == "tricky-word", rule.rule_type)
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

    @staticmethod
    def teacher_steps(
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

    @staticmethod
    def spelling_steps(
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
