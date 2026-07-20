# -*- coding: utf-8 -*-
"""Beginner-friendly sound cues derived from the local phonics references.

The Chinese text is deliberately labelled as an approximation.  It must stay
paired with audio and an articulation cue so learners do not turn consonants
into Chinese syllables by adding a trailing vowel.
"""

from typing import List, Optional, Sequence

APPROXIMATION_NOTE = "中文只作起步提示，不是标准答案；先听音频，再照口型模仿。"


PHONEME_SOUND_HINTS = {
    # Short and long vowels
    "/æ/": "接近短短的“哎”：嘴巴张大，声音短促",
    "/ɛ/": "接近“诶”：嘴角放松，短促收住",
    "/ɪ/": "接近短“衣”：轻、短，不要拉长",
    "/ɑ/": "接近“啊”：张口，声音从口腔后部出来",
    "/ɑː/": "接近“啊”：张口并稍微拉长",
    "/ʌ/": "接近短“啊”：嘴巴放松，快速收住",
    "/ə/": "轻轻的“呃”：只在弱读音节里一带而过",
    "/ɔ/": "接近“奥”：圆唇，声音短而稳",
    "/ɔː/": "接近“奥”：圆唇并拉长一点",
    "/ʊ/": "接近短“乌”：嘴唇放松，不要拉长",
    "/uː/": "接近“乌”：圆唇并拉长",
    "/iː/": "接近“衣”：嘴角微展并拉长",
    "/eɪ/": "接近“诶→衣”：两个口型顺滑过去",
    "/aɪ/": "接近“啊→衣”：从张口滑向嘴角展开",
    "/oʊ/": "接近“欧”：圆唇向前滑动",
    "/aʊ/": "接近“啊→乌”：张口后快速圆唇",
    "/ɔɪ/": "接近“奥→衣”：圆唇后滑向嘴角展开",
    "/ɝ/": "接近卷舌的“呃”：舌尖不碰上颚",
    "/ɚ/": "轻轻的卷舌“呃”：短而弱",
    "/ɑɹ/": "接近“啊儿”：先张口，再收成 r 音",
    "/ɔɹ/": "接近“奥儿”：圆唇后收成 r 音",
    "/ɛɹ/": "接近“诶儿”：短元音后收成 r 音",
    "/ɪɹ/": "接近“衣儿”：短而轻，再收成 r 音",

    # Consonants: the cue always warns against a trailing Chinese vowel.
    "/p/": "像“坡”开头：闭唇轻喷，只留 p，不读完整“坡”",
    "/b/": "像“波”开头：闭唇轻放，只留 b，不加尾音",
    "/t/": "像“特”开头：舌尖轻弹，只留 t，不加“呃”",
    "/d/": "像“得”开头：舌尖轻弹，只留 d，不读完整“得”",
    "/k/": "像“科”开头：舌根轻爆，只留 k，不读完整“科”",
    "/g/": "像“哥”开头：舌根轻爆，只留 g，不读完整“哥”",
    "/f/": "上齿轻碰下唇送气，像“夫”开头但不带尾音",
    "/v/": "上齿轻碰下唇并振动，像“乌”前的摩擦声",
    "/s/": "像蛇“嘶——”：牙齿靠近，持续送气",
    "/z/": "像小蜜蜂“滋——”：保持摩擦并振动声带",
    "/h/": "像哈气擦玻璃：只送气，不读“喝”",
    "/m/": "闭唇哼“嗯——”：气流从鼻子出来",
    "/n/": "舌尖顶上齿龈哼“嗯”：不要读成“呢”",
    "/l/": "舌尖顶上齿龈，让气流从两侧出；不要读“乐”",
    "/ɹ/": "嘴唇微圆，舌尖后卷但不碰上颚；不要读“若”",
    "/dʒ/": "像“枝”开头：舌前部先挡住再放开，不带尾音",
    "/j/": "像“耶”开头：快速滑向后面的元音",
    "/w/": "像“乌”开头：圆唇快速滑向后面的元音",
    "/kw/": "先发短 k，再立刻圆唇滑出 w",
    "/ks/": "短 k 紧接“嘶——”，两个音连在一起",
    "/ʃ/": "像提醒安静时“嘘——”：圆唇持续送气",
    "/tʃ/": "像火车 choo 的开头，接近“吃”但不带尾音",
    "/θ/": "舌尖轻放上下齿之间，只送气，不振动",
    "/ð/": "舌尖轻放上下齿之间，同时让声带振动",
    "/ŋ/": "接近“昂”的尾音：舌根抬起，气流从鼻子出",
    "/ŋk/": "先发后鼻音 ng，再用舌根短促收成 k",

    # Common endings and silent letters
    "/əl/": "轻轻带过“呃”，舌尖马上顶起收成 l",
    "/ʃən/": "接近轻短的“申”：sh 后接弱读音",
    "/ʒən/": "先发带振动的 zh，再接轻弱音",
    "/tʃɝ/": "ch 后接卷舌“呃”，两个音连起来",
    "/tʃər/": "ch 后接轻卷舌音，快速连起来",
    "/ɪd/": "短“衣”紧接 d，不要拆成两个汉字音",
    "/ɪŋ/": "短“衣”紧接后鼻音 ng",
    "/∅/": "静音：这个字母看得见，但在这里不出声",
}


WORD_PRONUNCIATION_HINTS = {
    "claude": "克劳德",
    "said": "赛德",
    "was": "沃兹",
    "one": "万",
    "two": "图",
    "does": "达兹",
    "could": "库德",
    "would": "乌德",
    "should": "舒德",
    "people": "皮普尔",
    "because": "比考兹",
    "television": "特勒维任",
}

PHONEME_ALIASES = {
    "r": "ɹ",
    "ar": "ɑɹ",
    "or": "ɔɹ",
    "er": "ɝ",
    "air": "ɛɹ",
    "ear": "ɪɹ",
    "oo": "uː",
    "u-short": "ʊ",
    "ay": "eɪ",
    "igh": "aɪ",
    "oa": "oʊ",
    "ow": "aʊ",
    "aw": "ɔ",
    "sh": "ʃ",
    "ch": "tʃ",
    "th": "θ",
    "th-voiced": "ð",
    "ng": "ŋ",
    "ngk": "ŋk",
    "ul": "əl",
    "shun": "ʃən",
    "zhun": "ʒən",
    "cher": "tʃɝ",
    "id": "ɪd",
    "ing": "ɪŋ",
}

VOWEL_SOUND_APPROXIMATIONS = {
    "æ": "艾",
    "ɛ": "诶",
    "ɪ": "衣",
    "ɑ": "啊",
    "ɑː": "啊",
    "ʌ": "阿",
    "ə": "呃",
    "ɔ": "奥",
    "ɔː": "奥",
    "ʊ": "乌",
    "uː": "乌",
    "iː": "衣",
    "eɪ": "诶",
    "aɪ": "艾",
    "oʊ": "欧",
    "aʊ": "奥",
    "ɔɪ": "奥伊",
    "ɝ": "尔",
    "ɚ": "尔",
    "ɑɹ": "阿尔",
    "ɔɹ": "奥尔",
    "ɛɹ": "埃尔",
    "ɪɹ": "伊尔",
    "əl": "尔",
    "ʃən": "申",
    "ʒən": "任",
    "tʃɝ": "彻",
    "tʃər": "彻",
    "ɪd": "伊德",
    "ɪŋ": "英",
    "juː": "尤",
}

CONSONANT_PREFIX_APPROXIMATIONS = {
    "p": "普",
    "b": "布",
    "t": "特",
    "d": "德",
    "k": "克",
    "g": "格",
    "f": "夫",
    "v": "维",
    "s": "斯",
    "z": "兹",
    "h": "哈",
    "m": "姆",
    "n": "恩",
    "l": "勒",
    "ɹ": "瑞",
    "dʒ": "吉",
    "j": "耶",
    "w": "乌",
    "kw": "夸",
    "ks": "克斯",
    "ʃ": "舒",
    "tʃ": "奇",
    "θ": "思",
    "ð": "兹",
    "ŋ": "嗯",
    "ŋk": "恩克",
}

CODA_APPROXIMATIONS = {
    "p": "普",
    "b": "布",
    "t": "特",
    "d": "德",
    "k": "克",
    "g": "格",
    "f": "夫",
    "v": "夫",
    "s": "斯",
    "z": "兹",
    "m": "姆",
    "n": "恩",
    "l": "尔",
    "ɹ": "儿",
    "dʒ": "吉",
    "tʃ": "奇",
    "θ": "思",
    "ð": "兹",
    "ŋ": "英",
    "ŋk": "恩克",
}

ONSET_VOWEL_APPROXIMATIONS = {
    ("", "æ"): "艾",
    ("", "ɛ"): "诶",
    ("", "ɪ"): "衣",
    ("", "ɑ"): "啊",
    ("", "ʌ"): "阿",
    ("", "ə"): "呃",
    ("", "ɔ"): "奥",
    ("", "uː"): "乌",
    ("", "iː"): "衣",
    ("", "eɪ"): "诶",
    ("", "aɪ"): "艾",
    ("", "oʊ"): "欧",
    ("b", "æ"): "巴",
    ("b", "ɛ"): "贝",
    ("b", "ɪ"): "比",
    ("b", "ʌ"): "巴",
    ("b", "ʊ"): "布",
    ("b", "uː"): "布",
    ("b", "iː"): "比",
    ("b", "eɪ"): "贝",
    ("b", "aɪ"): "拜",
    ("b", "oʊ"): "波",
    ("d", "æ"): "达",
    ("d", "ɛ"): "德",
    ("d", "ɪ"): "迪",
    ("d", "ʌ"): "达",
    ("d", "uː"): "杜",
    ("d", "iː"): "迪",
    ("d", "juː"): "丢",
    ("d", "eɪ"): "戴",
    ("d", "aɪ"): "戴",
    ("d", "oʊ"): "多",
    ("dʒ", "æ"): "贾",
    ("dʒ", "ɛ"): "杰",
    ("dʒ", "ɪ"): "吉",
    ("dʒ", "aɪ"): "杰",
    ("f", "æ"): "发",
    ("f", "ɛ"): "费",
    ("f", "ɪ"): "菲",
    ("f", "ʌ"): "方",
    ("f", "uː"): "夫",
    ("f", "iː"): "菲",
    ("f", "juː"): "菲尤",
    ("g", "æ"): "嘎",
    ("g", "ɛ"): "盖",
    ("g", "ɪ"): "吉",
    ("g", "ʌ"): "嘎",
    ("g", "uː"): "古",
    ("g", "oʊ"): "果",
    ("h", "æ"): "哈",
    ("h", "ɛ"): "亨",
    ("h", "ɪ"): "希",
    ("h", "ɑ"): "哈",
    ("h", "ʌ"): "哈",
    ("h", "oʊ"): "厚",
    ("h", "uː"): "胡",
    ("j", "ɛ"): "耶",
    ("j", "æ"): "呀",
    ("j", "uː"): "尤",
    ("j", "ʌ"): "呀",
    ("k", "æ"): "卡",
    ("k", "ɛ"): "凯",
    ("k", "ɪ"): "基",
    ("k", "ɑ"): "卡",
    ("k", "ʌ"): "卡",
    ("k", "ɔ"): "考",
    ("k", "ɔː"): "考",
    ("k", "uː"): "库",
    ("k", "ʊ"): "库",
    ("k", "iː"): "基",
    ("k", "eɪ"): "凯",
    ("k", "aɪ"): "凯",
    ("k", "oʊ"): "科",
    ("kw", "ɪ"): "奎",
    ("kw", "ɛ"): "奎",
    ("kw", "aɪ"): "奎",
    ("l", "æ"): "拉",
    ("l", "ɛ"): "勒",
    ("l", "ɪ"): "利",
    ("l", "ɑ"): "拉",
    ("l", "ʌ"): "拉",
    ("l", "ɔ"): "劳",
    ("l", "ɔː"): "劳",
    ("l", "ʊ"): "鲁",
    ("l", "uː"): "卢",
    ("l", "eɪ"): "雷",
    ("l", "aɪ"): "赖",
    ("l", "oʊ"): "洛",
    ("m", "æ"): "马",
    ("m", "ɛ"): "梅",
    ("m", "ɪ"): "米",
    ("m", "ɑ"): "马",
    ("m", "ʌ"): "马",
    ("m", "uː"): "木",
    ("m", "iː"): "米",
    ("m", "juː"): "缪",
    ("m", "eɪ"): "梅",
    ("m", "aɪ"): "麦",
    ("m", "oʊ"): "莫",
    ("n", "æ"): "纳",
    ("n", "ɛ"): "内",
    ("n", "ɪ"): "尼",
    ("n", "ʌ"): "纳",
    ("n", "uː"): "努",
    ("n", "iː"): "尼",
    ("n", "juː"): "纽",
    ("n", "eɪ"): "内",
    ("n", "aɪ"): "奈",
    ("n", "oʊ"): "诺",
    ("p", "æ"): "帕",
    ("p", "ɛ"): "佩",
    ("p", "ɪ"): "皮",
    ("p", "ɑ"): "帕",
    ("p", "ʌ"): "帕",
    ("p", "ʊ"): "普",
    ("p", "uː"): "普",
    ("p", "iː"): "皮",
    ("p", "juː"): "皮尤",
    ("p", "eɪ"): "佩",
    ("p", "aɪ"): "派",
    ("p", "oʊ"): "坡",
    ("ɹ", "æ"): "瑞",
    ("ɹ", "ɛ"): "瑞",
    ("ɹ", "ɪ"): "瑞",
    ("ɹ", "ʌ"): "润",
    ("ɹ", "uː"): "茹",
    ("ɹ", "eɪ"): "瑞",
    ("ɹ", "aɪ"): "赖",
    ("ɹ", "oʊ"): "柔",
    ("s", "æ"): "萨",
    ("s", "ɛ"): "塞",
    ("s", "ɪ"): "西",
    ("s", "ɑ"): "萨",
    ("s", "ʌ"): "桑",
    ("s", "uː"): "苏",
    ("s", "iː"): "西",
    ("s", "eɪ"): "塞",
    ("s", "aɪ"): "赛",
    ("s", "oʊ"): "搜",
    ("ʃ", "æ"): "沙",
    ("ʃ", "ɛ"): "谢",
    ("ʃ", "ɪ"): "希",
    ("ʃ", "ʌ"): "沙",
    ("ʃ", "ʊ"): "舒",
    ("ʃ", "uː"): "舒",
    ("t", "æ"): "塔",
    ("t", "ɛ"): "特",
    ("t", "ɪ"): "提",
    ("t", "ɑ"): "塔",
    ("t", "ʌ"): "塔",
    ("t", "uː"): "图",
    ("t", "iː"): "提",
    ("t", "juː"): "秋",
    ("t", "eɪ"): "泰",
    ("t", "aɪ"): "泰",
    ("t", "oʊ"): "托",
    ("tʃ", "æ"): "恰",
    ("tʃ", "ɛ"): "切",
    ("tʃ", "ɪ"): "奇",
    ("tʃ", "ʌ"): "恰",
    ("v", "æ"): "瓦",
    ("v", "ɛ"): "维",
    ("v", "ɪ"): "维",
    ("v", "ʌ"): "瓦",
    ("v", "iː"): "维",
    ("w", "æ"): "瓦",
    ("w", "ɛ"): "韦",
    ("w", "ɪ"): "威",
    ("w", "ɑ"): "瓦",
    ("w", "ʌ"): "瓦",
    ("w", "ʊ"): "乌",
    ("w", "uː"): "乌",
    ("w", "iː"): "威",
    ("w", "eɪ"): "威",
    ("w", "oʊ"): "沃",
    ("z", "æ"): "扎",
    ("z", "ɛ"): "泽",
    ("z", "ɪ"): "兹",
    ("z", "iː"): "兹",
    ("z", "uː"): "祖",
}

SYLLABLE_APPROXIMATIONS = {
    (("b",), "æ", ("t",)): "巴特",
    (("b",), "ʊ", ("k",)): "布克",
    (("b",), "ʌ", ("g",)): "巴格",
    (("d",), "æ", ("d",)): "达德",
    (("d",), "ɪ", ("d",)): "迪德",
    (("d",), "ɪ", ("g",)): "迪格",
    (("d",), "ɔ", ("g",)): "多格",
    (("dʒ",), "æ", ("m",)): "杰姆",
    (("f",), "æ", ("n",)): "凡",
    (("f",), "ʌ", ("n",)): "方",
    (("g",), "ʌ", ("m",)): "嘎姆",
    (("h",), "æ", ("t",)): "哈特",
    (("h",), "ɑ", ("t",)): "哈特",
    (("h",), "ɛ", ("n",)): "亨",
    (("k",), "æ", ("t",)): "卡特",
    (("k",), "ɪ", ("d",)): "基德",
    (("k",), "ɪ", ("t",)): "基特",
    (("m",), "æ", ("n",)): "曼",
    (("m",), "æ", ("p",)): "马普",
    (("m",), "æ", ("t",)): "马特",
    (("n",), "æ", ("p",)): "纳普",
    (("p",), "æ", ("t",)): "帕特",
    (("p",), "ɛ", ("n",)): "喷",
    (("p",), "ɪ", ("g",)): "皮格",
    (("p",), "ɪ", ("n",)): "品",
    (("p",), "ə", ("n",)): "盆",
    (("s",), "æ", ("d",)): "萨德",
    (("s",), "æ", ("t",)): "萨特",
    (("s",), "ɪ", ("t",)): "西特",
    (("s",), "ʌ", ("n",)): "桑",
    (("m",), "ʌ", ("ŋ",)): "芒",
    (("t",), "æ", ("p",)): "塔普",
    (("t",), "ɛ", ("n",)): "滕",
    (("t",), "ɪd", ()): "提德",
    (("v",), "ɛ", ("t",)): "维特",
    (("w",), "ɑ", ("n",)): "旺",
    (("w",), "ɛ", ("t",)): "韦特",
    (("z",), "ɪ", ("p",)): "兹普",
}


def sound_hint_for(phoneme: str) -> str:
    """Return an accessible cue while keeping audio as the source of truth."""

    return PHONEME_SOUND_HINTS.get(
        phoneme,
        "先点音频听清这个音，再模仿口型；不要直接念字母名称。",
    )


def _normalized_phoneme(phoneme: str) -> str:
    sound = (phoneme or "").strip().strip("/")
    sound = sound.replace("ˈ", "").replace("ˌ", "")
    return PHONEME_ALIASES.get(sound, sound)


def _is_vowel_sound(sound: str) -> bool:
    return sound in VOWEL_SOUND_APPROXIMATIONS


def _split_into_syllables(phonemes: Sequence[str]) -> List[tuple]:
    sounds = [_normalized_phoneme(phoneme) for phoneme in phonemes if phoneme and phoneme != "/∅/"]
    vowel_indexes = [index for index, sound in enumerate(sounds) if _is_vowel_sound(sound)]
    if not vowel_indexes:
        return [(tuple(sounds), "", tuple())] if sounds else []

    syllables = [{"onset": [], "vowel": sounds[index], "coda": []} for index in vowel_indexes]
    syllables[0]["onset"].extend(sounds[:vowel_indexes[0]])

    for syllable_index, (left, right) in enumerate(zip(vowel_indexes, vowel_indexes[1:])):
        between = sounds[left + 1:right]
        if len(between) <= 1:
            syllables[syllable_index + 1]["onset"].extend(between)
        else:
            syllables[syllable_index]["coda"].extend(between[:-1])
            syllables[syllable_index + 1]["onset"].append(between[-1])

    syllables[-1]["coda"].extend(sounds[vowel_indexes[-1] + 1:])
    return [
        (tuple(syllable["onset"]), syllable["vowel"], tuple(syllable["coda"]))
        for syllable in syllables
    ]


def _onset_vowel_approximation(onset: Sequence[str], vowel: str) -> Optional[str]:
    onset_key = "".join(onset)
    if (onset_key, vowel) in ONSET_VOWEL_APPROXIMATIONS:
        return ONSET_VOWEL_APPROXIMATIONS[(onset_key, vowel)]
    if len(onset) > 1:
        prefix = "".join(CONSONANT_PREFIX_APPROXIMATIONS.get(sound, "") for sound in onset[:-1])
        tail = _onset_vowel_approximation(onset[-1:], vowel)
        if prefix and tail:
            return f"{prefix}{tail}"
    if not onset:
        return VOWEL_SOUND_APPROXIMATIONS.get(vowel)
    prefix = "".join(CONSONANT_PREFIX_APPROXIMATIONS.get(sound, "") for sound in onset)
    vowel_text = VOWEL_SOUND_APPROXIMATIONS.get(vowel)
    return f"{prefix}{vowel_text}" if prefix and vowel_text else None


def _syllable_approximation(onset: Sequence[str], vowel: str, coda: Sequence[str]) -> Optional[str]:
    exact = SYLLABLE_APPROXIMATIONS.get((tuple(onset), vowel, tuple(coda)))
    if exact:
        return exact
    if not vowel:
        return "".join(CONSONANT_PREFIX_APPROXIMATIONS.get(sound, "") for sound in onset) or None
    base = _onset_vowel_approximation(onset, vowel)
    ending = "".join(CODA_APPROXIMATIONS.get(sound, "") for sound in coda)
    return f"{base}{ending}" if base else None


def word_pronunciation_hint_for(word: str, phonemes: Optional[Sequence[str]] = None):
    normalized_word = (word or "").strip().lower()
    curated = WORD_PRONUNCIATION_HINTS.get(normalized_word)
    if curated:
        return curated
    if not phonemes:
        return None

    syllables = _split_into_syllables(phonemes)
    parts = [_syllable_approximation(onset, vowel, coda) for onset, vowel, coda in syllables]
    if not parts or any(part is None for part in parts):
        return None
    return "".join(part for part in parts if part)
