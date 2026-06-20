# Beginner Decoding Choices Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace IPA keyboard entry in decoding exercises with three playable, curriculum-derived sound choices while retaining typed encoding practice.

**Architecture:** FastAPI freezes complete answer-choice metadata into each persisted study item. Vue renders the backend contract, submits the selected phoneme through the existing answer endpoint, and uses reviewed standalone sound audio or an explicit anchor-word fallback.

**Tech Stack:** FastAPI, SQLAlchemy, Vue 3, TypeScript, Element Plus, pytest, Node test runner.

---

### Task 1: Generate decoding choices

**Files:**
- Modify: `backend/app/services/phonics_service.py`
- Modify: `backend/tests/test_phonics_service.py`

- [ ] Add tests asserting three unique choices, one correct value, alternate anchor words, and either human audio or anchor fallback metadata.
- [ ] Run `PYTHONDONTWRITEBYTECODE=1 venv/bin/python -m pytest backend/tests/test_phonics_service.py -q` and confirm the new assertions fail because `answer_choices` is absent.
- [ ] Add `_build_decoding_choices(word)` and include its result only on decoding items.
- [ ] Re-run the focused service tests and require zero failures.

### Task 2: Render and submit playable choices

**Files:**
- Modify: `frontend/src/stores/learning.ts`
- Modify: `frontend/src/views/Study.vue`
- Modify: `frontend/tests/teacher-loop.test.mjs`

- [ ] Add source-contract tests requiring `answer_choices`, option buttons, `PhonemeAudio`, `AudioPlayer`, and an encoding-only input.
- [ ] Run `npm test` in `frontend` and confirm the new test fails.
- [ ] Extend `StudyItem`, render one button per decoding choice, play reviewed audio or anchor words, and submit the selected value.
- [ ] Re-run `npm test && npm run type-check` and require zero failures.

### Task 3: Verify the milestone

**Files:**
- Modify: `openspec/changes/phonics-english-teacher/tasks.md`
- Modify: `README.md`

- [ ] Run `PYTHONDONTWRITEBYTECODE=1 venv/bin/python -m pytest backend/tests -q`.
- [ ] Run `npm test && npm run build` in `frontend`.
- [ ] Run `openspec validate phonics-english-teacher --strict && git diff --check`.
- [ ] Mark milestone 17 complete only after all available checks pass; keep runtime-browser verification separately honest if the sandbox still blocks listeners.
