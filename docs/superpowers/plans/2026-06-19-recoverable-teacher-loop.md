# Recoverable Teacher Loop Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Persist active lessons, record bounded pronunciation evidence, and make the learner's daily target drive the real teacher workflow.

**Architecture:** SQLite owns active-session continuity and pronunciation-attempt records; authenticated FastAPI endpoints expose only the current learner's data. Vue restores the active lesson on mount and passes validated local preferences into dashboard and session requests.

**Tech Stack:** FastAPI, SQLAlchemy, SQLite, Pydantic, Vue 3, Pinia, TypeScript, Node test runner.

---

### Task 1: Persist active sessions

**Files:** `backend/app/models/phonics.py`, `backend/app/models/__init__.py`, `backend/app/services/phonics_service.py`, `backend/tests/test_phonics_service.py`

- [ ] Write tests proving a second service instance can recover and answer a session, another user cannot access it, and completion removes it from active lookup.
- [ ] Run the focused tests and confirm failure because sessions are process-memory-only.
- [ ] Add `PhonicsStudySession`, JSON serialization helpers, current-session lookup, owner checks, and completed state.
- [ ] Re-run focused tests and confirm pass.

### Task 2: Add recovery and pronunciation APIs

**Files:** `backend/app/models/phonics.py`, `backend/app/schemas/phonics.py`, `backend/app/routes/phonics.py`, `backend/app/services/phonics_service.py`, `backend/tests/test_phonics_api.py`

- [ ] Write API tests for current-session recovery, daily goal clamping, pronunciation submission, and mastery isolation.
- [ ] Run focused API tests and confirm 404/schema failures.
- [ ] Implement authenticated endpoints and response summaries.
- [ ] Re-run focused API tests and confirm pass.

### Task 3: Connect the Vue teacher loop

**Files:** `frontend/src/services/api.ts`, `frontend/src/stores/learning.ts`, `frontend/src/stores/preferences.ts`, `frontend/src/views/Study.vue`, `frontend/src/views/Dashboard.vue`, `frontend/src/views/Settings.vue`, `frontend/src/components/PronunciationPractice.vue`, `frontend/tests/teacher-loop.test.mjs`

- [ ] Write frontend tests requiring recovery, daily-target propagation, corrected setting copy, and pronunciation submission.
- [ ] Run frontend tests and confirm failure.
- [ ] Add API/store methods, automatic restore, default target integration, dashboard goal query, and assessed-event submission.
- [ ] Re-run frontend tests, type checking, and build.

### Task 4: Verify the complete milestone

**Files:** `openspec/changes/phonics-english-teacher/tasks.md`, `README.md`

- [ ] Run `venv/bin/python -m pytest backend/tests -q` and require all tests to pass.
- [ ] Run `npm test && npm run build` in `frontend` and require success.
- [ ] Run `openspec validate phonics-english-teacher --strict` and `git diff --check`.
- [ ] Verify authenticated refresh recovery, daily target, pronunciation submission, and mobile layout in the in-app browser.
- [ ] Mark milestone 16 complete only after evidence exists.
