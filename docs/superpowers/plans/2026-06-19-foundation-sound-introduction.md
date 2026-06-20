# Foundation Sound Introduction Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a persistent, non-certifying introduction lesson for `s a t p i n m d` before word-level teacher practice.

**Architecture:** A dedicated SQLAlchemy model records guided exposure separately from mastery. Authenticated FastAPI endpoints expose the next sound and accept validated completion. The Vue study page gates normal session start on foundation completion and uses existing human-audio components.

**Tech Stack:** FastAPI, SQLAlchemy, SQLite, Vue 3, TypeScript, Pinia, pytest, Node test runner.

---

### Task 1: Persist foundation introduction status

**Files:**
- Modify: `backend/app/models/phonics.py`
- Modify: `backend/app/models/__init__.py`
- Modify: `backend/app/schemas/phonics.py`
- Test: `backend/tests/test_phonics_service.py`

- [x] Write a failing test that completes starter `s`, reloads the service, and finds one introduction row while all skill/certification counts remain zero.
- [x] Run `PYTHONDONTWRITEBYTECODE=1 ./venv/bin/python -m pytest backend/tests/test_phonics_service.py -k foundation -q`; expect failure because the model and methods do not exist.
- [x] Add `PhonicsIntroductionProgress` with a unique `(user_id, rule_id)` constraint and request validation requiring one listen and three repetitions.
- [x] Add `get_foundation_status(user_id)` and `complete_foundation_sound(user_id, rule_id, heard_count, repetition_count)` to `PhonicsService`.
- [x] Rerun the focused test; expect pass.

### Task 2: Expose authenticated foundation APIs

**Files:**
- Modify: `backend/app/routes/phonics.py`
- Test: `backend/tests/test_phonics_api.py`

- [x] Write failing API tests for ordered status, invalid counts, non-starter rejection, idempotent completion, and user isolation.
- [x] Run `PYTHONDONTWRITEBYTECODE=1 ./venv/bin/python -m pytest backend/tests/test_phonics_api.py -k foundation -q`; expect 404 failures.
- [x] Add `GET /phonics/foundation` and `POST /phonics/foundation/{rule_id}/complete` using the authenticated user dependency.
- [x] Rerun focused API tests; expect pass.

### Task 3: Gate the study page with a Chinese introduction lesson

**Files:**
- Modify: `frontend/src/services/api.ts`
- Modify: `frontend/src/stores/learning.ts`
- Modify: `frontend/src/views/Study.vue`
- Test: `frontend/tests/teacher-loop.test.mjs`

- [x] Write a failing source-contract test requiring foundation fetch before `startSession`, reviewed `PhonemeAudio`, anchor-word `AudioPlayer`, playback-gated completion, and Chinese repetition commands.
- [x] Run `node --test frontend/tests/teacher-loop.test.mjs`; expect failure on missing foundation flow.
- [x] Add typed API/store methods and render one foundation item at a time before normal session controls.
- [x] Rerun the focused frontend test and `npm --prefix frontend run type-check`; expect pass.

### Task 4: Verify the complete gate

**Files:**
- Modify: `openspec/changes/phonics-english-teacher/tasks.md`

- [x] Run the complete backend suite.
- [x] Run complete frontend tests and production build.
- [x] Run strict OpenSpec validation, SQLite integrity, and `git diff --check`.
- [ ] Verify first/last sound playback, reload recovery, and transition to normal study in desktop/mobile browsers.
- [ ] Keep PWA pending unless every browser check has direct evidence.
