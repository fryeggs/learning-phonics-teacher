# Diagnostic Mastery Teacher Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a diagnostic and evidence-based learning path that proves separate reading and spelling competence and gives the learner a precise next action.

**Architecture:** Add one focused SQLAlchemy evidence model keyed by learner, rule, and skill mode. Extend the existing session service with diagnostic selection and mode-aware items, then derive learning-path and teacher-plan responses from evidence without external services.

**Tech Stack:** FastAPI, SQLAlchemy, SQLite, pytest, Vue 3, Pinia, TypeScript, Node test runner.

---

### Task 1: Bidirectional Evidence Model

**Files:**
- Modify: `backend/app/models/phonics.py`
- Modify: `backend/app/models/__init__.py`
- Test: `backend/tests/test_phonics_service.py`

- [ ] Add a failing test asserting that one correct decoding answer creates only decoding evidence and does not secure encoding.
- [ ] Run `./venv/bin/python -m pytest backend/tests/test_phonics_service.py::test_skill_evidence_tracks_modes_separately -q` and confirm the missing API failure.
- [ ] Add `PhonicsSkillEvidence(user_id, rule_id, skill_mode, correct_count, total_attempts, last_practiced)` with a unique learner/rule/mode constraint.
- [ ] Update answer recording to upsert the matching evidence row.
- [ ] Re-run the focused test and confirm it passes.

### Task 2: Mixed Diagnostic Sessions

**Files:**
- Modify: `backend/app/services/phonics_service.py`
- Modify: `backend/app/schemas/phonics.py`
- Test: `backend/tests/test_phonics_service.py`
- Test: `backend/tests/test_phonics_api.py`

- [ ] Add a failing test that starts `diagnostic` with at least four items and asserts both `decoding` and `encoding` modes across multiple units.
- [ ] Add a failing decoding-answer test using a normalized value such as `sh` for `/sh/`.
- [ ] Implement representative-per-unit selection and alternating modes.
- [ ] For decoding items, set `expected_answer` to the normalized phoneme and prompt for the target grapheme's sound; retain word spelling as the encoding answer.
- [ ] Return diagnostic mode counts and weak directions in the completion summary.
- [ ] Run all backend phonics tests and confirm zero failures.

### Task 3: Learning Path And Teacher Plan

**Files:**
- Modify: `backend/app/services/phonics_service.py`
- Modify: `backend/app/routes/phonics.py`
- Test: `backend/tests/test_phonics_service.py`
- Test: `backend/tests/test_phonics_api.py`

- [ ] Add a failing test showing a rule with decoding-only evidence remains insecure and requests encoding practice.
- [ ] Add a failing test showing the first unit is current while later units stay locked until prerequisites are secure.
- [ ] Implement `get_learning_path(user_id)` with rule evidence, unit readiness, unlock state, and `teacher_plan`.
- [ ] Add authenticated `GET /api/phonics/learning-path`.
- [ ] Include the same teacher plan in dashboard responses.
- [ ] Run service and API tests and confirm zero failures.

### Task 4: Diagnostic And Path UI

**Files:**
- Modify: `frontend/src/services/api.ts`
- Modify: `frontend/src/stores/learning.ts`
- Modify: `frontend/src/views/CharacterTest.vue`
- Modify: `frontend/src/views/Progress.vue`
- Modify: `frontend/src/views/Dashboard.vue`
- Modify: `frontend/src/components/AppLayout.vue`
- Test: `frontend/tests/teacher-ui.test.mjs`

- [ ] Add failing source-contract tests for a Diagnostic nav item, mode-aware diagnostic prompts, unit unlock states, and teacher-plan rationale.
- [ ] Add API/store methods for diagnostic sessions and learning path.
- [ ] Build the diagnostic view using the existing session answer flow, hiding encoding spellings and showing decoding words.
- [ ] Add readiness and locked/current/secure states to Progress and the next-action rationale to Dashboard.
- [ ] Run `npm test` and `npm run build`; confirm both exit zero.

### Task 5: Final Verification

**Files:**
- Modify: `README.md`
- Modify: `openspec/changes/phonics-english-teacher/tasks.md`

- [ ] Run all backend tests from a temporary copied backend with the declared test dependency available.
- [ ] Run frontend tests and production build.
- [ ] Run `openspec validate phonics-english-teacher` and `git diff --check -- Learning`.
- [ ] Start local services, verify diagnostic and learning-path APIs, and retry browser verification using the available control backends.
- [ ] Scan the final target tree for credentials and generated-file pollution, then update task checkboxes using only verified evidence.
