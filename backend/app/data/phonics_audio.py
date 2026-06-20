# -*- coding: utf-8 -*-
"""Reviewed human recordings for core American-English teaching sounds."""

from dataclasses import dataclass


BASE = "https://www.soundcityreading.net/uploads/3/7/6/1/37611941"
ALPHABET_PAGE = "https://www.soundcityreading.net/individual-alphabet-sounds---abc-order.html"
BEYOND_PAGE = "https://www.soundcityreading.net/sound-pictures-with-letters-and-letter-patterns---part-2.html"
CREDIT = "Sound City Reading / Kathryn J. Davis"


@dataclass(frozen=True)
class HumanAudio:
    filename: str
    source_filename: str
    source_page: str

    @property
    def local_url(self) -> str:
        return f"/audio/phonics/human/{self.filename}"

    @property
    def source_url(self) -> str:
        return f"{BASE}/{self.source_filename}"


def _alphabet(filename: str, source_filename: str) -> HumanAudio:
    return HumanAudio(filename, source_filename, ALPHABET_PAGE)


def _beyond(filename: str, source_filename: str) -> HumanAudio:
    return HumanAudio(filename, source_filename, BEYOND_PAGE)


HUMAN_AUDIO_BY_PHONEME = {
    "/p/": _alphabet("p.mp3", "alphasounds-p-2.mp3"),
    "/b/": _alphabet("b.mp3", "alphasounds-b.mp3"),
    "/t/": _alphabet("t.mp3", "alphasounds-t.mp3"),
    "/d/": _alphabet("d.mp3", "alphasounds-d.mp3"),
    "/k/": _alphabet("k.mp3", "alphasounds-k.mp3"),
    "/g/": _alphabet("g.mp3", "alphasounds-g.mp3"),
    "/f/": _alphabet("f.mp3", "alphasounds-f.mp3"),
    "/v/": _alphabet("v.mp3", "alphasounds-v.mp3"),
    "/s/": _alphabet("s.mp3", "alphasounds-s.mp3"),
    "/z/": _alphabet("z.mp3", "alphasounds-z.mp3"),
    "/h/": _alphabet("h.mp3", "alphasounds-h.mp3"),
    "/m/": _alphabet("m.mp3", "alphasounds-m.mp3"),
    "/n/": _alphabet("n.mp3", "alphasounds-n.mp3"),
    "/l/": _alphabet("l.mp3", "alphasounds-l.mp3"),
    "/ɹ/": _alphabet("r.mp3", "alphasounds-r.mp3"),
    "/dʒ/": _alphabet("j.mp3", "alphasounds-j.mp3"),
    "/j/": _alphabet("y.mp3", "alphasounds-y.mp3"),
    "/w/": _alphabet("w.mp3", "alphasounds-w.mp3"),
    "/kw/": _alphabet("kw.mp3", "alphasounds-q.mp3"),
    "/ks/": _alphabet("ks.mp3", "alphasounds-x.mp3"),
    "/æ/": _alphabet("short-a.mp3", "alphasounds-a.mp3"),
    "/ɛ/": _alphabet("short-e.mp3", "alphasounds-e.mp3"),
    "/ɪ/": _alphabet("short-i.mp3", "alphasounds-i.mp3"),
    "/ɑ/": _alphabet("short-o.mp3", "alphasounds-o-sh.mp3"),
    "/ʌ/": _alphabet("short-u.mp3", "alphasounds-u-sh.mp3"),
    "/eɪ/": _alphabet("long-a.mp3", "btalpha-7-a-long.mp3"),
    "/iː/": _alphabet("long-e.mp3", "btalpha-2-e-long.mp3"),
    "/aɪ/": _alphabet("long-i.mp3", "btalpha-i-long.mp3"),
    "/oʊ/": _alphabet("long-o.mp3", "btalpha-3-o-long.mp3"),
    "/juː/": _alphabet("long-u.mp3", "btalpha-10-u-long.mp3"),
    "/uː/": _alphabet("oo-long.mp3", "btalpha-6-o-dotted.mp3"),
    "/ʊ/": _alphabet("oo-short.mp3", "btalpha-13-u-dotted.mp3"),
    "/ɔ/": _alphabet("aw.mp3", "btalpha-14-a-dotted.mp3"),
    "/ʃ/": _beyond("sh.mp3", "btalpha-1-sh.mp3"),
    "/tʃ/": _beyond("ch.mp3", "btalpha-8-ch.mp3"),
    "/θ/": _beyond("th-unvoiced.mp3", "btalpha-4-th-soft.mp3"),
    "/ð/": _beyond("th-voiced.mp3", "btalpha-5-th-hard.mp3"),
    "/ŋ/": _beyond("ng.mp3", "btalpha-9-ng.mp3"),
    "/aʊ/": _beyond("ow.mp3", "btalpha-12-ow.mp3"),
    "/ɔɪ/": _beyond("oy.mp3", "btalpha-11-oy.mp3"),
    "/ʒ/": _beyond("zh.mp3", "btalpha-15-zh.mp3"),
}


HUMAN_AUDIO_SEQUENCE_BY_PHONEME = {
    "/ŋk/": ("/ŋ/", "/k/"),
    "/ɑɹ/": ("/ɑ/", "/ɹ/"),
    "/ɔɹ/": ("/ɔ/", "/ɹ/"),
    "/ɛɹ/": ("/ɛ/", "/ɹ/"),
    "/ɪd/": ("/ɪ/", "/d/"),
    "/ɪŋ/": ("/ɪ/", "/ŋ/"),
    "/ɪɹ/": ("/ɪ/", "/ɹ/"),
}


def human_audio_for(phoneme: str):
    return HUMAN_AUDIO_BY_PHONEME.get(phoneme)


def human_audio_sequence_for(phoneme: str):
    parts = HUMAN_AUDIO_SEQUENCE_BY_PHONEME.get(phoneme, ())
    recordings = tuple(HUMAN_AUDIO_BY_PHONEME[part] for part in parts)
    return recordings
