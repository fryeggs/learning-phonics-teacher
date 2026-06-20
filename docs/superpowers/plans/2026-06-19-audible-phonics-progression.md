# Audible Phonics And Progression Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make every visible pronunciation label playable through truthful human-audio or representative-word behavior and replace the coarse course grouping with a cumulative evidence-based teaching progression.

**Architecture:** Extend the backend rule DTO with a playback kind and ordered audio URL list while preserving `sound_audio_url`. A reusable Vue component plays ordered URLs; tricky words use whole-word playback and never masquerade as atomic phonemes.

**Tech Stack:** FastAPI, SQLAlchemy, Vue 3, TypeScript, Pinia, Node test runner, pytest.

---

### Task 1: Define truthful audio metadata

**Files:** `backend/app/data/phonics_audio.py`, `backend/app/models/phonics.py`, `backend/tests/test_phonics_human_audio.py`

- [x] Write failing tests for one-file atomic sounds, ordered sound sequences, and whole-word tricky rules.
- [x] Run `PYTHONDONTWRITEBYTECODE=1 ./venv/bin/python -m pytest backend/tests/test_phonics_human_audio.py -q` and confirm the expected failure.
- [x] Add explicit sequence metadata and return `sound_audio_urls`, `sound_audio_kind`, and anchor-word fallback without synthesizing IPA.
- [x] Rerun the focused test and confirm it passes.

### Task 2: Play ordered recordings

**Files:** `frontend/src/components/PhonemeAudio.vue`, `frontend/src/stores/learning.ts`, `frontend/tests/settings-and-sound-families.test.mjs`

- [x] Add a failing source-contract test requiring `srcs`, sequential `ended` handling, and complete cleanup.
- [x] Run `npm --prefix frontend test` and confirm failure.
- [x] Implement ordered playback while retaining the single-`src` API.
- [x] Rerun frontend tests and confirm they pass.

### Task 3: Remove silent pronunciation labels

**Files:** `frontend/src/utils/soundFamilies.mjs`, `frontend/src/views/Characters.vue`, `frontend/tests/settings-and-sound-families.test.mjs`

- [x] Add failing tests requiring playback metadata in both family directions and an action adjacent to every visible pronunciation label.
- [x] Run the focused test and confirm failure.
- [x] Render `听这个音`, `听组合音`, or `听代表词` according to metadata.
- [x] Rerun frontend tests and confirm they pass.

### Task 4: Implement cumulative course phases

**Files:** `frontend/src/views/Characters.vue`, `backend/app/data/phonics_seed.py`, `backend/tests/test_phonics_service.py`, `frontend/tests/teacher-ui.test.mjs`

- [x] Add failing tests for six phases and early decodable-word productivity.
- [x] Run focused backend/frontend tests and confirm failure.
- [x] Add explicit phase metadata without changing rule identity or learner evidence.
- [x] Rerun focused tests and confirm they pass.

### Task 5: Enforce the pre-PWA gate

**Files:** `openspec/changes/phonics-english-teacher/tasks.md`, `README.md`

- [ ] Run the complete backend suite.
- [ ] Run frontend tests, type check, and production build.
- [ ] Run strict OpenSpec validation, audio asset audit, and SQLite integrity check.
- [ ] Verify all playback paths in desktop and mobile browsers.
- [ ] Keep the PWA milestone closed unless every gate has direct evidence.
