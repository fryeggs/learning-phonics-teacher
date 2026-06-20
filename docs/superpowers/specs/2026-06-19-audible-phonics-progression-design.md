# Audible Phonics And Evidence-Based Progression Design

## Problem

The curriculum exposes 62 distinct pronunciation labels, but only 40 have reviewed standalone human recordings. The spelling-family view also renders IPA labels without a playback control even when a recording exists. Some tricky-word rows misuse the `phoneme` field for a whole-word transcription, which makes the interface imply that a complete word is one phoneme.

The current four-stage browser is useful as a reference index but is too coarse to be the teaching progression.

## Teaching Decision

Use systematic synthetic phonics with cumulative, bidirectional practice:

1. Introduce a small, high-utility set of grapheme-phoneme correspondences containing consonants and a short vowel.
2. Immediately blend left to right for reading and segment spoken words for spelling.
3. Add correspondences incrementally so every new lesson reuses prior knowledge.
4. Teach common consonant digraphs and adjacent consonants after simple CVC blending is stable.
5. Teach long-vowel structures, remaining vowel teams, r-controlled vowels, complex endings, and uncommon alternatives from simple to complex.
6. Introduce irregular high-frequency words gradually, marking only the irregular portion.

The longest-match algorithm remains a word-analysis rule for recognizing multi-letter graphemes. It is not the curriculum order. English has five primary vowel letters, not six fixed vowel sounds; `y` can act as a vowel, and vowel-phoneme counts vary by accent.

This follows the IES foundational-skills guide and UK Department for Education SSP criteria: connect speech segments to letters, blend left to right, reverse the process for spelling, begin with a productive set of correspondences, and progress cumulatively from simple to complex.

## Audio Contract

Every visible pronunciation label has an adjacent playback action.

- `human-recording`: play one reviewed standalone human recording.
- `human-sequence`: play a declared sequence of reviewed standalone recordings for a taught sound sequence such as `/ŋk/` or `/ɪd/`.
- `anchor-word`: when no accurate standalone source exists, play the representative word and label the action `听代表词`, not `听这个音`.
- `whole-word`: tricky-word transcriptions are presented and played as whole words; they are never described as a phoneme.

The API returns a list of playable audio URLs and a playback kind while preserving the old single URL during migration. The frontend playback component accepts one or more URLs and plays them sequentially without overlap.

## Course Presentation

The default course view uses six cumulative phases: 起步拼读、短元音扩展、辅音组合、长元音结构、复杂元音、词尾与例外. Reference grouping does not prove mastery; certification still requires independent decoding, encoding, transfer, and delayed retention.

## Verification

- Backend tests prove each active rule returns truthful playback metadata.
- Frontend tests prove every visible IPA or whole-word transcription has an adjacent playback action.
- Asset tests prove each declared local MP3 exists and is non-empty.
- Browser verification covers rule, spelling-family, sound-family, and study-choice playback.
- Full tests, build, OpenSpec validation, and database integrity pass before PWA work starts.

