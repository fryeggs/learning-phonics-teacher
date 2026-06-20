# Complete Phonics Mapping And Clear Audio Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make every study word teach a complete grapheme-to-phoneme path and make reference pronunciation consistently intelligible on the target Mac.

**Architecture:** Keep the existing FastAPI/Vue boundaries. Generate complete segment arrays in the versioned seed layer, expose structured sound-map objects from the service, and render them in the study page. Move browser voice ranking into a pure tested frontend utility; the Vue audio component only handles loading, playback, and errors.

**Tech Stack:** Python 3.12, FastAPI, SQLAlchemy, pytest, Vue 3, TypeScript, Web Speech API, Node test runner, OpenSpec.

---

### Task 1: Lock Correct Phonics Behavior With Backend Tests

**Files:**
- Modify: `backend/tests/test_phonics_service.py`
- Modify: `backend/app/data/phonics_seed.py`
- Modify: `backend/app/services/phonics_service.py`

- [ ] Add a test asserting the `p` rule's `pat` item has graphemes `p, a, t`, phonemes `/p/, /æ/, /t/`, roles `consonant, vowel, consonant`, and blend text `/p/ /æ/ /t/ -> pat`.
- [ ] Add representative tests for `ship`, `rain`, `cake`, `bird`, and `said` so digraphs, vowel teams, split digraphs, R-controlled vowels, and irregular words remain single teaching codes.
- [ ] Add a seed-wide invariant test that grapheme and phoneme arrays have equal lengths, contain no empty segment, and reconstruct each regular word after removing `_` from split-digraph notation.
- [ ] Run `venv/bin/pytest backend/tests/test_phonics_service.py -q` and confirm the new assertions fail because the current seed returns `p|at` and pseudo-phonetic values.

### Task 2: Build Complete IPA Sound Maps

**Files:**
- Modify: `backend/app/data/phonics_seed.py`
- Modify: `backend/app/services/phonics_service.py`
- Modify: `frontend/src/stores/learning.ts`

- [ ] Replace pseudo-phonetic rule values with broad American-English IPA, including `/æ/`, `/ɛ/`, `/ɪ/`, `/ɑ/`, `/ʌ/`, `/ʃ/`, `/tʃ/`, `/θ/`, `/ð/`, `/ŋ/`, and common vowel-team phonemes.
- [ ] Replace `_segments_for` with deterministic longest-code segmentation that gives priority to the current word's taught pattern, split digraphs, and curated irregular words, then falls back to single-letter codes.
- [ ] Store complete grapheme and phoneme arrays in every seeded `PhonicsWord`; leave unresolved codes visibly marked rather than inventing a sound.
- [ ] Add `sound_map` and `blend_text` in `_build_item`, with roles derived from the matched rule type.
- [ ] Run `venv/bin/pytest backend/tests/test_phonics_service.py -q` until all backend phonics tests pass.

### Task 3: Lock And Implement Safe Voice Selection

**Files:**
- Create: `frontend/src/utils/voiceSelection.mjs`
- Create: `frontend/src/voice-selection-module.d.ts`
- Modify: `frontend/tests/teacher-ui.test.mjs`
- Modify: `frontend/src/components/AudioPlayer.vue`

- [ ] Add Node tests with fake voices proving `Albert`, `Bad News`, `Bells`, `Bubbles`, and similar effects are excluded and Samantha/Google/Microsoft natural US voices outrank generic voices.
- [ ] Add an asynchronous-loading test proving an initially empty voice list can resolve after `voiceschanged` and times out cleanly.
- [ ] Run `cd frontend && npm test` and confirm the new tests fail because the utility does not exist.
- [ ] Implement a pure rank/filter function and a voice-list loader with a bounded wait.
- [ ] Make `AudioPlayer.vue` await the utility, use a normal voice only, lower word rates to clear teaching speeds, and show a Chinese error if no suitable voice is present.
- [ ] Run `cd frontend && npm test` until all frontend tests pass.

### Task 4: Render The Teaching Model In Chinese

**Files:**
- Modify: `frontend/src/views/Study.vue`
- Modify: `frontend/src/views/Home.vue`
- Modify: `frontend/tests/teacher-ui.test.mjs`

- [ ] Add a UI test requiring visible labels for `元音字母`, `辅音字母`, `字母组合`, and the roughly 44-sound explanation.
- [ ] Add a UI test requiring study items to iterate over `item.sound_map`, show grapheme, IPA, Chinese role, and blend result.
- [ ] Render stable sound tiles in `Study.vue` without revealing the spelling before an encoding answer is submitted.
- [ ] Add concise foundation guidance to `Home.vue`: five primary vowel letters, `y` sometimes as a vowel, 21 consonant letters, and roughly 44 speech sounds.
- [ ] Run `cd frontend && npm test && npm run build` and confirm tests and production type-check/build pass.

### Task 5: End-to-End Verification

**Files:**
- Modify: `openspec/changes/phonics-english-teacher/tasks.md`

- [ ] Run `venv/bin/pytest backend/tests -q` and record the exact pass count.
- [ ] Run `cd frontend && npm test && npm run build` and record the exact pass/build result.
- [ ] Run `openspec validate phonics-english-teacher --strict`.
- [ ] Query the local API for a teacher session and confirm `pat` contains the complete three-segment map with `/æ/`.
- [ ] Open the authenticated study page in Chrome, verify Chinese foundation guidance and sound tiles visually, and trigger normal/slow reference audio while confirming the selected voice is not a novelty voice.
- [ ] Mark milestone 10 complete only after all evidence succeeds; report that intelligibility is technically improved but the learner's subjective listening check remains human evidence.
