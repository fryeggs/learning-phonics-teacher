# Settings And Sound Families Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add complete learner-facing account settings and turn the adjusted phonics PDF's useful mind-map structure into a trustworthy bidirectional sound-family learning view.

**Architecture:** Extend the existing authenticated `/api/users` boundary with narrowly scoped profile and password operations. Keep playback preferences local in a focused Pinia store, then derive sound families in the Vue rule library from the existing curriculum response so no second phonics truth source is introduced.

**Tech Stack:** FastAPI, SQLAlchemy, Pydantic, passlib, Vue 3, Pinia, TypeScript, Element Plus, Node test runner, pytest.

---

### Task 1: Safe Account API

**Files:**
- Modify: `backend/app/schemas/user.py`
- Modify: `backend/app/services/user_service.py`
- Modify: `backend/app/routes/users.py`
- Create: `backend/tests/test_user_settings_api.py`

- [ ] Write API tests proving a learner can update `full_name`, `email`, and `age`, cannot self-assign `is_admin` or `current_level`, receives a conflict for another learner's email, and must provide the correct old password before changing password.
- [ ] Run `PYTHONDONTWRITEBYTECODE=1 venv/bin/python -m pytest backend/tests/test_user_settings_api.py -q` and confirm the new tests fail because the safe schemas and password route do not exist.
- [ ] Add `LearnerProfileUpdate` with only `full_name`, `email`, and `age`, plus `PasswordChange` with `current_password` and a validated `new_password`.
- [ ] Make `UserService.update_learner_profile` enforce email uniqueness and make `change_password` verify then replace the password hash.
- [ ] Expose `PUT /api/users/profile` and `POST /api/users/password` using the safe schemas and Chinese error messages.
- [ ] Re-run the focused tests and the complete backend suite.

### Task 2: Settings And Playback Preferences

**Files:**
- Create: `frontend/src/stores/preferences.ts`
- Create: `frontend/src/views/Settings.vue`
- Modify: `frontend/src/router/index.ts`
- Modify: `frontend/src/components/AppLayout.vue`
- Modify: `frontend/src/components/AudioPlayer.vue`
- Modify: `frontend/src/services/api.ts`
- Modify: `frontend/src/stores/auth.ts`
- Modify: `frontend/tests/teacher-ui.test.mjs`

- [ ] Add source-level UI tests requiring a `/settings` route, visible `设置` menu command, editable profile fields, old/new password fields, and a persisted `speechRate` preference consumed by `AudioPlayer`.
- [ ] Run `npm test` and confirm only the new settings assertions fail for missing behavior.
- [ ] Implement a local preferences store with validated `speechRate`, `dailyMinutes`, and `showIpa` values persisted under one versioned local-storage key.
- [ ] Build the Chinese settings page with account and learning tabs, inline validation, save states, and explicit success/error feedback.
- [ ] Connect profile changes through `usersAPI`, update Pinia/local user data after success, and connect password changes through the new endpoint.
- [ ] Route the header `设置` command to `/settings` and make shared word playback use the stored rate unless a component explicitly requests slow practice.
- [ ] Re-run frontend tests and type-check/build.

### Task 3: PDF-Informed Bidirectional Sound Families

**Files:**
- Create: `frontend/src/utils/soundFamilies.ts`
- Modify: `frontend/src/views/Characters.vue`
- Modify: `frontend/tests/teacher-ui.test.mjs`
- Modify: `README.md`

- [ ] Add tests for grouping curriculum rules by phoneme and for visible `按字母找声音` / `按声音找拼写` controls with Chinese meanings.
- [ ] Run `npm test` and confirm failures identify the absent sound-family utility and view.
- [ ] Implement pure grouping helpers that deduplicate graphemes, keep only curriculum-backed phonemes, and select short representative word lists with Chinese meanings.
- [ ] Add a compact mode control to the rule library: the existing staged rule cards remain the default, while sound-family mode presents one sound with all known spellings and representative words.
- [ ] Document that the adjusted PDF contributed the mind-map organization but not authoritative IPA/audio data.
- [ ] Re-run frontend tests and production build.

### Task 4: Final Verification

**Files:**
- Modify: `openspec/changes/phonics-english-teacher/tasks.md`

- [ ] Run `PYTHONDONTWRITEBYTECODE=1 venv/bin/python -m pytest backend/tests -q` and record the pass count.
- [ ] Run `npm test && npm run build` in `frontend` and record test/build output.
- [ ] Run `openspec validate phonics-english-teacher --strict`.
- [ ] Start the existing development services without stopping unrelated services, then verify login, settings save, password error handling, preference persistence, and both sound-family directions in an authenticated browser.
- [ ] Mark milestones 14 and 15 complete only for checks supported by fresh evidence; leave any blocked browser-only item unchecked and report the exact blocker.
