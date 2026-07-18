# -*- coding: utf-8 -*-
"""Curated phonics curriculum seed data based on the local natural phonics PDFs."""

UNIT_ORDER = [
    ("consonants-1", "辅音第一组", ["p", "b", "t", "d", "c/k", "g", "f", "v"]),
    ("consonants-2", "辅音第二组", ["s", "z", "h", "m", "n", "l", "r", "j", "y", "w", "qu"]),
    ("short-vowels", "短元音", ["a", "e", "i", "o", "u", "y"]),
    ("long-vowels-1", "长元音基础", ["long-a", "long-e", "long-i", "long-o", "long-u", "long-y"]),
    ("split-digraphs", "分离元音组合", ["a_e", "e_e", "i_e", "o_e", "u_e"]),
    ("vowel-teams", "元音组合第一组", ["ai", "ay", "ea", "ee", "ey", "ie", "igh"]),
    ("long-vowels-4", "元音组合第二组", ["oa", "ow", "ew", "ui", "ue"]),
    ("r-controlled-vowels", "r 控制元音", ["ar", "er", "ir", "or", "ur"]),
    ("consonant-digraphs", "辅音字母组合", ["x", "soft-c", "soft-g", "s-voiced", "sh", "ch", "th", "th-voiced", "wh", "ph", "ck", "ng", "nk", "tch", "dge"]),
    ("alternate-vowels", "元音的其他拼写", ["oo-long", "oo-short", "ou", "ow-out", "oi", "oy", "au", "aw", "ea-short", "air", "ear"]),
    ("silent-letters", "不发音字母组合", ["kn", "wr", "mb", "gn"]),
    ("word-endings", "常见词尾", ["le-ending", "tion", "sion", "ture", "ed-t", "ed-d", "ed-id", "ing"]),
    ("tricky-words", "不规则高频词", ["tricky-said", "tricky-was", "tricky-one", "tricky-two", "tricky-does", "tricky-could", "tricky-would", "tricky-should", "tricky-people", "tricky-because"]),
]

STARTER_RULE_KEYS = ["s", "a", "t", "p", "i", "n", "m", "d"]

# The first independent word lessons must stay inside the eight sounds that
# children have already heard in the foundation loop.  Keep at least three
# words per rule so decoding and encoding can both collect transfer evidence
# without quietly introducing a later vowel or consonant.
STARTER_PRACTICE_WORDS = {
    "s": ["sit", "sad", "sat"],
    "a": ["sat", "man", "ant"],
    "t": ["tap", "sat", "mat"],
    "p": ["pat", "pin", "nap"],
    "i": ["it", "sit", "pin"],
    "n": ["nap", "pin", "man"],
    "m": ["man", "map", "mat"],
    "d": ["dad", "did", "dim"],
}

TEACHING_UNIT_ORDER = [
    "consonants-1",
    "consonants-2",
    "short-vowels",
    "consonant-digraphs",
    "split-digraphs",
    "long-vowels-1",
    "vowel-teams",
    "long-vowels-4",
    "r-controlled-vowels",
    "alternate-vowels",
    "silent-letters",
    "word-endings",
    "tricky-words",
]


def _teaching_order_by_key():
    starter_rank = {key: index for index, key in enumerate(STARTER_RULE_KEYS)}
    unit_rank = {slug: index for index, slug in enumerate(TEACHING_UNIT_ORDER)}
    entries = []
    for unit_slug, _, graphemes in UNIT_ORDER:
        for position, item in enumerate(graphemes):
            key = "short-y" if unit_slug == "short-vowels" and item == "y" else item
            if key in starter_rank:
                rank = (0, starter_rank[key], position)
            else:
                rank = (1, unit_rank[unit_slug], position)
            entries.append((rank, key))
    return {key: order for order, (_, key) in enumerate(sorted(entries), start=1)}


TEACHING_ORDER_BY_KEY = _teaching_order_by_key()

RULE_GRAPHEMES = {
    "long-a": "a",
    "long-e": "e",
    "long-i": "i",
    "long-o": "o",
    "long-u": "u",
    "long-y": "y",
    "soft-c": "c",
    "soft-g": "g",
    "s-voiced": "s",
    "th-voiced": "th",
    "oo-long": "oo",
    "oo-short": "oo",
    "ow-out": "ow",
    "ea-short": "ea",
    "le-ending": "le",
    "ed-t": "ed",
    "ed-d": "ed",
    "ed-id": "ed",
    "tricky-said": "said",
    "tricky-was": "was",
    "tricky-one": "one",
    "tricky-two": "two",
    "tricky-does": "does",
    "tricky-could": "could",
    "tricky-would": "would",
    "tricky-should": "should",
    "tricky-people": "people",
    "tricky-because": "because",
}

RULE_DETAILS = {
    "p": ("/p/", "consonant", ["pat", "pen", "pig", "pin", "nap"]),
    "b": ("/b/", "consonant", ["bat", "bed", "bug"]),
    "t": ("/t/", "consonant", ["top", "ten", "tap", "sat", "mat"]),
    "d": ("/d/", "consonant", ["dog", "dig", "dad", "did", "dim", "mad"]),
    "c/k": ("/k/", "consonant", ["cat", "kid", "kit"]),
    "g": ("/g/", "consonant", ["gum", "gap", "get"]),
    "f": ("/f/", "consonant", ["fan", "fig", "fun"]),
    "v": ("/v/", "consonant", ["van", "vet", "vest"]),
    "s": ("/s/", "consonant", ["sun", "sit", "sad", "sat"]),
    "z": ("/z/", "consonant", ["zip", "zoo", "buzz"]),
    "h": ("/h/", "consonant", ["hat", "hot", "hen"]),
    "m": ("/m/", "consonant", ["man", "map", "mop", "mat"]),
    "n": ("/n/", "consonant", ["net", "nap", "nut", "pin", "man"]),
    "l": ("/l/", "consonant", ["leg", "lip", "log"]),
    "r": ("/r/", "consonant", ["rat", "run", "red"]),
    "j": ("/j/", "consonant", ["jam", "jet", "jog"]),
    "y": ("/y/", "consonant", ["yes", "yet", "yap"]),
    "w": ("/w/", "consonant", ["wet", "win", "web"]),
    "qu": ("/kw/", "consonant-digraph", ["quiz", "quit", "quick"]),
    "a": ("/a/", "short-vowel", ["rat", "man", "ant", "sat"]),
    "e": ("/e/", "short-vowel", ["egg", "elf", "sled"]),
    "i": ("/i/", "short-vowel", ["it", "sit", "milk", "pin", "pit"]),
    "o": ("/o/", "short-vowel", ["on", "hot", "box"]),
    "u": ("/u/", "short-vowel", ["bug", "bus", "cup"]),
    "short-y": ("/i/", "short-vowel", ["gym", "myth", "system"]),
    "long-a": ("/ay/", "long-vowel", ["table", "apron", "baby"]),
    "long-e": ("/ee/", "long-vowel", ["me", "he", "we"]),
    "long-i": ("/igh/", "long-vowel", ["tiger", "pilot", "silent"]),
    "long-o": ("/oa/", "long-vowel", ["open", "robot", "no"]),
    "long-u": ("/yoo/", "long-vowel", ["unit", "music", "pupil"]),
    "long-y": ("/igh/", "long-vowel", ["my", "fly", "sky"]),
    "a_e": ("/ay/", "split-digraph", ["cake", "make", "name"]),
    "e_e": ("/ee/", "split-digraph", ["these", "scene", "complete"]),
    "i_e": ("/igh/", "split-digraph", ["bike", "time", "five"]),
    "o_e": ("/oa/", "split-digraph", ["home", "note", "rope"]),
    "u_e": ("/yoo/", "split-digraph", ["cube", "cute", "mule"]),
    "ai": ("/ay/", "vowel-team", ["rain", "train", "mail"]),
    "ay": ("/ay/", "vowel-team", ["day", "play", "tray"]),
    "ea": ("/ee/", "vowel-team", ["eat", "team", "leaf"]),
    "ee": ("/ee/", "vowel-team", ["see", "tree", "green"]),
    "ey": ("/ee/", "vowel-team", ["key", "monkey", "valley"]),
    "ie": ("/ee/", "vowel-team", ["chief", "field", "piece"]),
    "igh": ("/igh/", "vowel-team", ["night", "light", "right"]),
    "oa": ("/oa/", "vowel-team", ["boat", "coat", "road"]),
    "ow": ("/oa/", "vowel-team", ["snow", "low", "bowl"]),
    "ew": ("/yoo/", "vowel-team", ["new", "few", "dew"]),
    "ui": ("/oo/", "vowel-team", ["fruit", "suit", "juice"]),
    "ue": ("/oo/", "vowel-team", ["blue", "true", "glue"]),
    "ar": ("/ar/", "r-controlled", ["car", "star", "farm"]),
    "er": ("/er/", "r-controlled", ["her", "fern", "term"]),
    "ir": ("/er/", "r-controlled", ["bird", "girl", "shirt"]),
    "or": ("/or/", "r-controlled", ["corn", "fork", "storm"]),
    "ur": ("/er/", "r-controlled", ["burn", "turn", "nurse"]),
    "x": ("/ks/", "consonant", ["box", "fox", "six"]),
    "soft-c": ("/s/", "consonant-alternative", ["cent", "city", "cycle"]),
    "soft-g": ("/j/", "consonant-alternative", ["gem", "giant", "gym"]),
    "s-voiced": ("/z/", "consonant-alternative", ["rose", "music", "has"]),
    "sh": ("/sh/", "consonant-digraph", ["ship", "shop", "fish"]),
    "ch": ("/ch/", "consonant-digraph", ["chin", "chat", "much"]),
    "th": ("/th/", "consonant-digraph", ["thin", "moth", "bath"]),
    "th-voiced": ("/th-voiced/", "consonant-digraph", ["this", "that", "them"]),
    "wh": ("/w/", "consonant-digraph", ["when", "whip", "which"]),
    "ph": ("/f/", "consonant-digraph", ["phone", "graph", "dolphin"]),
    "ck": ("/k/", "consonant-digraph", ["back", "neck", "duck"]),
    "ng": ("/ng/", "consonant-digraph", ["ring", "song", "wing"]),
    "nk": ("/ngk/", "consonant-digraph", ["bank", "pink", "sink"]),
    "tch": ("/ch/", "consonant-trigraph", ["match", "catch", "kitchen"]),
    "dge": ("/j/", "consonant-trigraph", ["badge", "bridge", "edge"]),
    "oo-long": ("/oo/", "vowel-team", ["moon", "food", "room"]),
    "oo-short": ("/u-short/", "vowel-team", ["book", "foot", "look"]),
    "ou": ("/ow/", "vowel-team", ["cloud", "round", "sound"]),
    "ow-out": ("/ow/", "vowel-team", ["cow", "town", "brown"]),
    "oi": ("/oy/", "vowel-team", ["coin", "soil", "point"]),
    "oy": ("/oy/", "vowel-team", ["boy", "toy", "enjoy"]),
    "au": ("/aw/", "vowel-team", ["haul", "sauce", "August", "claude"]),
    "aw": ("/aw/", "vowel-team", ["saw", "claw", "yawn"]),
    "ea-short": ("/e/", "vowel-team-alternative", ["bread", "head", "ready"]),
    "air": ("/air/", "vowel-team", ["chair", "fair", "hair"]),
    "ear": ("/eer/", "vowel-team", ["dear", "hear", "near"]),
    "kn": ("/n/", "silent-letter", ["knee", "know", "knife"]),
    "wr": ("/r/", "silent-letter", ["write", "wrist", "wrap"]),
    "mb": ("/m/", "silent-letter", ["lamb", "comb", "thumb"]),
    "gn": ("/n/", "silent-letter", ["gnat", "sign", "design"]),
    "le-ending": ("/ul/", "word-ending", ["table", "little", "apple"]),
    "tion": ("/shun/", "word-ending", ["station", "action", "nation"]),
    "sion": ("/zhun/", "word-ending", ["vision", "decision", "television"]),
    "ture": ("/cher/", "word-ending", ["picture", "nature", "future"]),
    "ed-t": ("/t/", "word-ending", ["jumped", "looked", "helped"]),
    "ed-d": ("/d/", "word-ending", ["played", "called", "cleaned"]),
    "ed-id": ("/id/", "word-ending", ["wanted", "needed", "started"]),
    "ing": ("/ing/", "word-ending", ["jumping", "singing", "looking"]),
    "tricky-said": ("/sed/", "tricky-word", ["said"]),
    "tricky-was": ("/wuz/", "tricky-word", ["was"]),
    "tricky-one": ("/wun/", "tricky-word", ["one"]),
    "tricky-two": ("/too/", "tricky-word", ["two"]),
    "tricky-does": ("/duz/", "tricky-word", ["does"]),
    "tricky-could": ("/kud/", "tricky-word", ["could"]),
    "tricky-would": ("/wud/", "tricky-word", ["would"]),
    "tricky-should": ("/shud/", "tricky-word", ["should"]),
    "tricky-people": ("/pee-pul/", "tricky-word", ["people"]),
    "tricky-because": ("/bih-koz/", "tricky-word", ["because"]),
}

# Broad American-English IPA used for visible teaching. The local PDFs distinguish
# letters from sounds and use IPA; these values replace the earlier mnemonic spellings.
IPA_BY_RULE = {
    "p": "/p/", "b": "/b/", "t": "/t/", "d": "/d/", "c/k": "/k/",
    "g": "/g/", "f": "/f/", "v": "/v/", "s": "/s/", "z": "/z/",
    "h": "/h/", "m": "/m/", "n": "/n/", "l": "/l/", "r": "/ɹ/",
    "j": "/dʒ/", "y": "/j/", "w": "/w/", "qu": "/kw/",
    "a": "/æ/", "e": "/ɛ/", "i": "/ɪ/", "o": "/ɑ/", "u": "/ʌ/", "short-y": "/ɪ/",
    "long-a": "/eɪ/", "long-e": "/iː/", "long-i": "/aɪ/", "long-o": "/oʊ/",
    "long-u": "/juː/", "long-y": "/aɪ/", "a_e": "/eɪ/", "e_e": "/iː/",
    "i_e": "/aɪ/", "o_e": "/oʊ/", "u_e": "/juː/", "ai": "/eɪ/", "ay": "/eɪ/",
    "ea": "/iː/", "ee": "/iː/", "ey": "/iː/", "ie": "/iː/", "igh": "/aɪ/",
    "oa": "/oʊ/", "ow": "/oʊ/", "ew": "/juː/", "ui": "/uː/", "ue": "/uː/",
    "ar": "/ɑɹ/", "er": "/ɝ/", "ir": "/ɝ/", "or": "/ɔɹ/", "ur": "/ɝ/",
    "x": "/ks/", "soft-c": "/s/", "soft-g": "/dʒ/", "s-voiced": "/z/",
    "sh": "/ʃ/", "ch": "/tʃ/", "th": "/θ/", "th-voiced": "/ð/", "wh": "/w/",
    "ph": "/f/", "ck": "/k/", "ng": "/ŋ/", "nk": "/ŋk/", "tch": "/tʃ/", "dge": "/dʒ/",
    "oo-long": "/uː/", "oo-short": "/ʊ/", "ou": "/aʊ/", "ow-out": "/aʊ/",
    "oi": "/ɔɪ/", "oy": "/ɔɪ/", "au": "/ɔ/", "aw": "/ɔ/", "ea-short": "/ɛ/",
    "air": "/ɛɹ/", "ear": "/ɪɹ/", "kn": "/n/", "wr": "/ɹ/", "mb": "/m/", "gn": "/n/",
    "le-ending": "/əl/", "tion": "/ʃən/", "sion": "/ʒən/", "ture": "/tʃɝ/",
    "ed-t": "/t/", "ed-d": "/d/", "ed-id": "/ɪd/", "ing": "/ɪŋ/",
    "tricky-said": "/sɛd/", "tricky-was": "/wʌz/", "tricky-one": "/wʌn/",
    "tricky-two": "/tuː/", "tricky-does": "/dʌz/", "tricky-could": "/kʊd/",
    "tricky-would": "/wʊd/", "tricky-should": "/ʃʊd/", "tricky-people": "/ˈpiːpəl/",
    "tricky-because": "/bɪˈkɔz/",
}

RULE_DETAILS = {
    key: (IPA_BY_RULE[key], rule_type, words)
    for key, (_, rule_type, words) in RULE_DETAILS.items()
}

SINGLE_LETTER_IPA = {
    "a": "/æ/", "b": "/b/", "c": "/k/", "d": "/d/", "e": "/ɛ/", "f": "/f/",
    "g": "/g/", "h": "/h/", "i": "/ɪ/", "j": "/dʒ/", "k": "/k/", "l": "/l/",
    "m": "/m/", "n": "/n/", "o": "/ɑ/", "p": "/p/", "q": "/k/", "r": "/ɹ/",
    "s": "/s/", "t": "/t/", "u": "/ʌ/", "v": "/v/", "w": "/w/", "x": "/ks/",
    "y": "/j/", "z": "/z/",
}

STABLE_MULTI_CODES = {
    "tch": "/tʃ/", "dge": "/dʒ/", "igh": "/aɪ/", "tion": "/ʃən/", "sion": "/ʒən/",
    "ture": "/tʃər/", "air": "/ɛr/", "ear": "/ɪr/", "sh": "/ʃ/", "ch": "/tʃ/",
    "th": "/θ/", "wh": "/w/", "ph": "/f/", "ck": "/k/", "ng": "/ŋ/", "nk": "/ŋk/",
    "qu": "/kw/", "ai": "/eɪ/", "ay": "/eɪ/", "ee": "/iː/", "ea": "/iː/",
    "ey": "/iː/", "ie": "/iː/", "oa": "/oʊ/", "ow": "/oʊ/", "ew": "/juː/",
    "ui": "/uː/", "ue": "/uː/", "ar": "/ɑɹ/", "er": "/ɝ/", "ir": "/ɝ/",
    "or": "/ɔɹ/", "ur": "/ɝ/", "oo": "/uː/", "ou": "/aʊ/", "oi": "/ɔɪ/",
    "oy": "/ɔɪ/", "au": "/ɔ/", "aw": "/ɔ/", "kn": "/n/", "wr": "/ɹ/",
    "mb": "/m/", "gn": "/n/", "ing": "/ɪŋ/",
    "ff": "/f/", "gg": "/g/", "ll": "/l/", "pp": "/p/", "ss": "/s/", "tt": "/t/", "zz": "/z/",
}

# English spelling is not one-to-one. These curated course words need lexical
# disambiguation so supporting letters are never taught with a guessed sound.
WORD_SOUND_OVERRIDES = {
    "action": [("a", "/æ/"), ("c", "/k/"), ("tion", "/ʃən/")],
    "apple": [("a", "/æ/"), ("pp", "/p/"), ("le", "/əl/")],
    "apron": [("a", "/eɪ/"), ("p", "/p/"), ("r", "/ɹ/"), ("o", "/ə/"), ("n", "/n/")],
    "baby": [("b", "/b/"), ("a", "/eɪ/"), ("b", "/b/"), ("y", "/iː/")],
    "buzz": [("b", "/b/"), ("u", "/ʌ/"), ("zz", "/z/")],
    "called": [("c", "/k/"), ("a", "/ɔ/"), ("ll", "/l/"), ("ed", "/d/")],
    "claude": [("c", "/k/"), ("l", "/l/"), ("au", "/ɔː/"), ("d", "/d/"), ("e", "/∅/")],
    "city": [("c", "/s/"), ("i", "/ɪ/"), ("t", "/t/"), ("y", "/iː/")],
    "cleaned": [("c", "/k/"), ("l", "/l/"), ("ea", "/iː/"), ("n", "/n/"), ("ed", "/d/")],
    "comb": [("c", "/k/"), ("o", "/oʊ/"), ("mb", "/m/")],
    "complete": [("c", "/k/"), ("o", "/ə/"), ("m", "/m/"), ("p", "/p/"), ("l", "/l/"), ("e_e", "/iː/"), ("t", "/t/")],
    "cycle": [("c", "/s/"), ("y", "/aɪ/"), ("c", "/k/"), ("le", "/əl/")],
    "decision": [("d", "/d/"), ("e", "/ɪ/"), ("c", "/s/"), ("i", "/ɪ/"), ("sion", "/ʒən/")],
    "design": [("d", "/d/"), ("e", "/ɪ/"), ("s", "/z/"), ("i", "/aɪ/"), ("gn", "/n/")],
    "dew": [("d", "/d/"), ("ew", "/uː/")],
    "dolphin": [("d", "/d/"), ("o", "/ɑ/"), ("l", "/l/"), ("ph", "/f/"), ("i", "/ɪ/"), ("n", "/n/")],
    "egg": [("e", "/ɛ/"), ("gg", "/g/")],
    "future": [("f", "/f/"), ("u", "/juː/"), ("ture", "/tʃɝ/")],
    "giant": [("g", "/dʒ/"), ("i", "/aɪ/"), ("a", "/ə/"), ("n", "/n/"), ("t", "/t/")],
    "girl": [("g", "/g/"), ("ir", "/ɝ/"), ("l", "/l/")],
    "gym": [("g", "/dʒ/"), ("y", "/ɪ/"), ("m", "/m/")],
    "kitchen": [("k", "/k/"), ("i", "/ɪ/"), ("tch", "/tʃ/"), ("e", "/ə/"), ("n", "/n/")],
    "knife": [("kn", "/n/"), ("i_e", "/aɪ/"), ("f", "/f/")],
    "leaf": [("l", "/l/"), ("ea", "/iː/"), ("f", "/f/")],
    "little": [("l", "/l/"), ("i", "/ɪ/"), ("tt", "/t/"), ("le", "/əl/")],
    "looked": [("l", "/l/"), ("oo", "/ʊ/"), ("k", "/k/"), ("ed", "/t/")],
    "looking": [("l", "/l/"), ("oo", "/ʊ/"), ("k", "/k/"), ("ing", "/ɪŋ/")],
    "monkey": [("m", "/m/"), ("o", "/ʌ/"), ("n", "/ŋ/"), ("k", "/k/"), ("ey", "/iː/")],
    "music": [("m", "/m/"), ("u", "/juː/"), ("s", "/z/"), ("i", "/ɪ/"), ("c", "/k/")],
    "nation": [("n", "/n/"), ("a", "/eɪ/"), ("tion", "/ʃən/")],
    "nature": [("n", "/n/"), ("a", "/eɪ/"), ("ture", "/tʃɝ/")],
    "needed": [("n", "/n/"), ("ee", "/iː/"), ("d", "/d/"), ("ed", "/ɪd/")],
    "new": [("n", "/n/"), ("ew", "/uː/")],
    "open": [("o", "/oʊ/"), ("p", "/p/"), ("e", "/ə/"), ("n", "/n/")],
    "phone": [("ph", "/f/"), ("o_e", "/oʊ/"), ("n", "/n/")],
    "picture": [("p", "/p/"), ("i", "/ɪ/"), ("c", "/k/"), ("ture", "/tʃɝ/")],
    "pilot": [("p", "/p/"), ("i", "/aɪ/"), ("l", "/l/"), ("o", "/ə/"), ("t", "/t/")],
    "pupil": [("p", "/p/"), ("u", "/juː/"), ("p", "/p/"), ("i", "/ə/"), ("l", "/l/")],
    "ready": [("r", "/ɹ/"), ("ea", "/ɛ/"), ("d", "/d/"), ("y", "/iː/")],
    "rose": [("r", "/ɹ/"), ("o_e", "/oʊ/"), ("s", "/z/")],
    "scene": [("sc", "/s/"), ("e_e", "/iː/"), ("n", "/n/")],
    "sign": [("s", "/s/"), ("i", "/aɪ/"), ("gn", "/n/")],
    "silent": [("s", "/s/"), ("i", "/aɪ/"), ("l", "/l/"), ("e", "/ə/"), ("n", "/n/"), ("t", "/t/")],
    "sled": [("s", "/s/"), ("l", "/l/"), ("e", "/ɛ/"), ("d", "/d/")],
    "started": [("s", "/s/"), ("t", "/t/"), ("ar", "/ɑɹ/"), ("t", "/t/"), ("ed", "/ɪd/")],
    "station": [("s", "/s/"), ("t", "/t/"), ("a", "/eɪ/"), ("tion", "/ʃən/")],
    "system": [("s", "/s/"), ("y", "/ɪ/"), ("s", "/s/"), ("t", "/t/"), ("e", "/ə/"), ("m", "/m/")],
    "table": [("t", "/t/"), ("a", "/eɪ/"), ("b", "/b/"), ("le", "/əl/")],
    "television": [("t", "/t/"), ("e", "/ɛ/"), ("l", "/l/"), ("e", "/ə/"), ("v", "/v/"), ("i", "/ɪ/"), ("sion", "/ʒən/")],
    "these": [("th", "/ð/"), ("e_e", "/iː/"), ("s", "/z/")],
    "tiger": [("t", "/t/"), ("i", "/aɪ/"), ("g", "/g/"), ("er", "/ɝ/")],
    "unit": [("u", "/juː/"), ("n", "/n/"), ("i", "/ɪ/"), ("t", "/t/")],
    "vision": [("v", "/v/"), ("i", "/ɪ/"), ("sion", "/ʒən/")],
    "wanted": [("w", "/w/"), ("a", "/ɑ/"), ("n", "/n/"), ("t", "/t/"), ("ed", "/ɪd/")],
    "write": [("wr", "/ɹ/"), ("i_e", "/aɪ/"), ("t", "/t/")],
}

MEANINGS = {
    "action": "行动", "ant": "蚂蚁", "apple": "苹果", "apron": "围裙", "August": "八月",
    "baby": "婴儿", "back": "背部；后面", "badge": "徽章", "bank": "银行", "bat": "蝙蝠；球棒",
    "bath": "洗澡", "because": "因为", "bed": "床", "bike": "自行车", "bird": "鸟",
    "blue": "蓝色", "boat": "小船", "book": "书", "bowl": "碗", "box": "盒子",
    "boy": "男孩", "bread": "面包", "bridge": "桥", "brown": "棕色", "bug": "小虫",
    "burn": "燃烧", "bus": "公交车", "buzz": "嗡嗡声", "cake": "蛋糕", "called": "叫作；打电话了",
    "car": "汽车", "cat": "猫", "catch": "接住", "cent": "美分", "chair": "椅子",
    "chat": "聊天", "chief": "首领", "chin": "下巴", "city": "城市", "claw": "爪子",
    "claude": "克劳德（人名）", "cleaned": "清洁了", "cloud": "云", "coat": "外套", "coin": "硬币", "comb": "梳子",
    "complete": "完成；完整的", "corn": "玉米", "could": "能够", "cow": "奶牛", "cube": "立方体",
    "cup": "杯子", "cute": "可爱的", "cycle": "循环；骑自行车", "dad": "爸爸", "day": "白天；一天",
    "dear": "亲爱的", "decision": "决定", "design": "设计", "dew": "露水", "did": "做了", "dig": "挖", "dim": "昏暗的",
    "does": "做（第三人称）", "dog": "狗", "dolphin": "海豚", "duck": "鸭子", "eat": "吃",
    "edge": "边缘", "egg": "鸡蛋", "elf": "小精灵", "enjoy": "喜欢；享受", "fair": "公平的；集市",
    "fan": "风扇", "farm": "农场", "fern": "蕨类植物", "few": "少数", "field": "田野",
    "fig": "无花果", "fish": "鱼", "five": "五", "fly": "飞；苍蝇", "food": "食物",
    "foot": "脚", "fork": "叉子", "fox": "狐狸", "fruit": "水果", "fun": "乐趣",
    "future": "未来", "gap": "缺口", "gem": "宝石", "get": "得到", "giant": "巨人",
    "girl": "女孩", "glue": "胶水", "gnat": "小飞虫", "graph": "图表", "green": "绿色",
    "gum": "口香糖", "gym": "健身房", "hair": "头发", "has": "有", "hat": "帽子",
    "haul": "拖；搬运", "he": "他", "head": "头", "hear": "听见", "helped": "帮助了",
    "hen": "母鸡", "her": "她；她的", "home": "家", "hot": "热的", "it": "它",
    "jam": "果酱", "jet": "喷气式飞机", "jog": "慢跑", "juice": "果汁", "jumped": "跳了",
    "jumping": "正在跳", "key": "钥匙", "kid": "孩子", "kit": "工具包", "kitchen": "厨房",
    "knee": "膝盖", "knife": "刀", "know": "知道", "lamb": "羔羊", "leaf": "叶子",
    "leg": "腿", "light": "光；轻的", "lip": "嘴唇", "little": "小的", "log": "原木",
    "look": "看", "looked": "看了", "looking": "正在看", "low": "低的", "mail": "邮件",
    "mad": "生气的", "make": "制作", "man": "男人", "map": "地图", "mat": "垫子", "match": "比赛；火柴", "me": "我（宾格）",
    "milk": "牛奶", "monkey": "猴子", "moon": "月亮", "mop": "拖把", "moth": "飞蛾",
    "much": "许多", "mule": "骡子", "music": "音乐", "my": "我的", "myth": "神话",
    "name": "名字", "nap": "小睡", "nation": "国家", "nature": "自然", "near": "附近的",
    "neck": "脖子", "needed": "需要了", "net": "网", "new": "新的", "night": "夜晚",
    "no": "不；没有", "note": "笔记", "nurse": "护士", "nut": "坚果", "on": "在……上；开启",
    "one": "一", "open": "打开；开放的", "pat": "轻拍", "pen": "钢笔", "people": "人们",
    "phone": "电话", "picture": "图片", "piece": "一片；一件", "pig": "猪", "pilot": "飞行员", "pin": "别针", "pit": "小坑",
    "pink": "粉色", "play": "玩", "played": "玩了", "point": "点；指向", "pupil": "学生；瞳孔",
    "quick": "快的", "quit": "退出", "quiz": "小测验", "rain": "雨", "rat": "老鼠",
    "ready": "准备好的", "red": "红色", "right": "右边；正确的", "ring": "戒指；铃声", "road": "道路",
    "robot": "机器人", "room": "房间", "rope": "绳子", "rose": "玫瑰", "round": "圆的；一轮",
    "run": "跑", "sad": "难过的", "said": "说了", "sat": "坐下了", "sauce": "酱汁", "saw": "看见了；锯子",
    "scene": "场景", "see": "看见", "ship": "船", "shirt": "衬衫", "shop": "商店",
    "should": "应该", "sign": "标志；签名", "silent": "安静的；不发音的", "singing": "正在唱歌", "sink": "水槽；下沉",
    "sit": "坐", "six": "六", "sky": "天空", "sled": "雪橇", "snow": "雪",
    "soil": "土壤", "song": "歌曲", "sound": "声音", "star": "星星", "started": "开始了",
    "station": "车站", "storm": "暴风雨", "suit": "西装；适合", "sun": "太阳", "system": "系统",
    "table": "桌子", "tap": "轻敲；水龙头", "team": "团队", "television": "电视", "ten": "十",
    "term": "术语；学期", "that": "那个", "them": "他们（宾格）", "these": "这些", "thin": "薄的；瘦的",
    "this": "这个", "thumb": "拇指", "tiger": "老虎", "time": "时间", "top": "顶部",
    "town": "城镇", "toy": "玩具", "train": "火车；训练", "tray": "托盘", "tree": "树",
    "true": "真的", "turn": "转弯；轮到", "two": "二", "unit": "单元", "valley": "山谷",
    "van": "厢式货车", "vest": "背心", "vet": "兽医", "vision": "视力；愿景", "wanted": "想要了",
    "was": "是（am/is 的过去式）", "we": "我们", "web": "网；网页", "wet": "湿的", "when": "什么时候",
    "which": "哪一个", "whip": "鞭子", "win": "赢", "wing": "翅膀", "would": "将会；愿意",
    "wrap": "包裹", "wrist": "手腕", "write": "写", "yap": "狂吠", "yawn": "打哈欠",
    "yes": "是的", "yet": "还；尚未", "zip": "拉链；快速移动", "zoo": "动物园",
}


def _target_tokens(grapheme):
    return [token for token in grapheme.split("/") if token]


def _complete_sound_map(word, grapheme, phoneme, rule_type):
    word = word.lower()
    grapheme = grapheme.lower()
    if word in WORD_SOUND_OVERRIDES:
        return WORD_SOUND_OVERRIDES[word]
    if rule_type == "tricky-word":
        return [(word, phoneme)]

    if "_" in grapheme:
        first, last = grapheme.split("_", 1)
        first_pos = word.find(first)
        last_pos = word.rfind(last)
        if first_pos >= 0 and last_pos > first_pos:
            before = _complete_sound_map(word[:first_pos], "", "", "support")
            middle = _complete_sound_map(word[first_pos + len(first):last_pos], "", "", "support")
            return before + [(grapheme, phoneme)] + middle

    segments = []
    position = 0
    targets = sorted(_target_tokens(grapheme), key=len, reverse=True)
    multi_codes = sorted(STABLE_MULTI_CODES, key=len, reverse=True)
    while position < len(word):
        target = next((token for token in targets if word.startswith(token, position)), None)
        if target:
            segments.append((target, phoneme))
            position += len(target)
            targets = []
            continue

        code = next((token for token in multi_codes if word.startswith(token, position)), None)
        if code:
            segments.append((code, STABLE_MULTI_CODES[code]))
            position += len(code)
            continue

        letter = word[position]
        sound = SINGLE_LETTER_IPA.get(letter, "/?/" )
        if letter == "c" and position + 1 < len(word) and word[position + 1] in "eiy":
            sound = "/s/"
        elif letter == "g" and position + 1 < len(word) and word[position + 1] in "eiy":
            sound = "/dʒ/"
        elif letter == "e" and position == len(word) - 1:
            sound = "/∅/"
        segments.append((letter, sound))
        position += 1
    return segments


def _rule_summary(grapheme, phoneme, rule_type):
    if rule_type == "tricky-word":
        return f"{grapheme} 是不规则词：部分拼写不符合最常见的拼读规则，需要把整个单词和读音 {phoneme} 一起记住。"
    if rule_type == "split-digraph":
        return f"{grapheme} 是分离元音组合：中间虽然隔着辅音字母，前后仍共同表示 {phoneme}。"
    if rule_type in {"vowel-team", "r-controlled"}:
        return f"字母组合 {grapheme} 要作为一个整体看，通常表示读音 {phoneme}。"
    if rule_type == "short-vowel":
        return f"在短单词中，{grapheme} 后面接辅音时，通常读短音 {phoneme}。"
    return f"字母或字母组合 {grapheme} 通常表示读音 {phoneme}。"


def build_seed_rules():
    rules = []
    for unit_slug, unit_title, graphemes in UNIT_ORDER:
        for item in graphemes:
            key = "short-y" if unit_slug == "short-vowels" and item == "y" else item
            order = TEACHING_ORDER_BY_KEY[key]
            grapheme = RULE_GRAPHEMES.get(key, item)
            phoneme, rule_type, words = RULE_DETAILS[key]
            title = f"学习 {grapheme} 的读音"
            rule = {
                "slug": f"{unit_slug}-{key.replace('/', '-')}",
                "unit_slug": unit_slug,
                "unit_title": unit_title,
                "lesson_order": order,
                "title": title,
                "grapheme": grapheme,
                "phoneme": phoneme,
                "rule_type": rule_type,
                "rule_summary": _rule_summary(grapheme, phoneme, rule_type),
                "teacher_tip": f"先指出 {grapheme}，说出 {phoneme}，再从左到右把各个音连起来。",
                "common_mistake": f"不要先念字母名称；拼读时要使用它在单词中的声音 {phoneme}。",
                "level": max(1, min(4, 1 + order // 14)),
                "words": [],
            }
            for word in words:
                sound_map = _complete_sound_map(word, grapheme, phoneme, rule_type)
                grapheme_segments = [segment for segment, _ in sound_map]
                phoneme_segments = [sound for _, sound in sound_map]
                rule["words"].append(
                    {
                        "word": word,
                        "meaning": MEANINGS[word],
                        "phoneme_segments": "|".join(phoneme_segments),
                        "grapheme_segments": "|".join(grapheme_segments),
                        "decoding_steps": "|".join(
                            [
                                f"看块：{' · '.join(grapheme_segments)}。",
                                "说音：点着每个字母块只发一个音，辅音后不加“呃”。",
                                f"连读：按顺序把 {sum(sound != '/∅/' for sound in phoneme_segments)} 个声音滑在一起，读出 {word}。",
                            ]
                        ),
                        "spelling_hint": f"听词 → 拆音 → 写块：{' · '.join(grapheme_segments)}。",
                        "difficulty": max(1, min(5, 1 + len(word) // 4)),
                        "is_tricky": rule_type == "tricky-word",
                    }
                )
            rules.append(rule)
    return rules


PHONICS_RULES = build_seed_rules()
