# Admin Account Deletion And Publication Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add safe administrator account deletion, deploy it to the running Learning server, and publish sanitized reproducible server projects to public GitHub repositories.

**Architecture:** The FastAPI admin route delegates transactional dependent-row cleanup to `UserService`; the Vue administrator console requires exact-username confirmation before calling the API. Publication uses clean repositories generated from the server deployment while excluding runtime and copyrighted data.

**Tech Stack:** FastAPI, SQLAlchemy, SQLite, Vue 3, TypeScript, Element Plus, Node test runner, pytest, Docker Compose, GitHub CLI.

---

### Task 1: Backend deletion contract

**Files:**
- Modify: `backend/tests/test_admin_api.py`
- Modify: `backend/app/services/user_service.py`
- Modify: `backend/app/routes/admin.py`

- [ ] Add failing tests for administrator deletion, dependent-row cleanup, non-admin rejection, self-deletion rejection, and unknown user handling.
- [ ] Run `./venv/bin/python -m pytest backend/tests/test_admin_api.py -q` and verify the new tests fail because the DELETE route is absent.
- [ ] Implement `UserService.delete_user_by_admin()` with explicit dependent-model deletes and one commit, rolling back on failure.
- [ ] Implement `DELETE /api/admin/users/{user_id}` with existing administrator dependency and self-protection.
- [ ] Re-run the focused backend tests and verify all pass.

### Task 2: Administrator console deletion flow

**Files:**
- Modify: `frontend/tests/admin-console.test.mjs`
- Modify: `frontend/src/services/api.ts`
- Modify: `frontend/src/views/AdminUsers.vue`

- [ ] Add failing tests for the DELETE API call, destructive action, exact-username confirmation, self-protection, and list reload.
- [ ] Run `npm --prefix frontend test` and verify the new assertions fail for the missing UI flow.
- [ ] Add `adminAPI.deleteUser(userId)`.
- [ ] Add an Element Plus destructive button and prompt requiring the exact username; refresh results only after success.
- [ ] Re-run the frontend tests and verify all pass.

### Task 3: Specification and complete verification

**Files:**
- Modify: `openspec/changes/phonics-english-teacher/tasks.md`
- Modify: `README.md`
- Modify: `docs/DEPLOYMENT.md`

- [ ] Document the deletion semantics and sanitized publication boundary.
- [ ] Run the complete backend test suite, frontend test suite, production build, `openspec validate phonics-english-teacher --strict`, and `git diff --check`.
- [ ] Run a filename/content secret scan and verify no runtime data or external MP3 files are tracked.

### Task 4: Server deployment

**Files:**
- Deploy sanitized application files to `/media/qingshan/D/Learning` without replacing `.env`, databases, media, or backups.

- [ ] Create and verify an online SQLite backup.
- [ ] Synchronize only application source and build definitions.
- [ ] Rebuild and restart only `learning-backend-1` and `learning-frontend-1`.
- [ ] Verify container health, existing Tailscale mappings, authentication, account deletion through a disposable user, API, PWA, and audio endpoints.

### Task 5: GitHub publication

**Files:**
- Create repository: `fryeggs/learning-phonics-teacher`
- Create repository: `fryeggs/server-deployments`

- [ ] Commit the verified Learning source on `main` and create the public GitHub repository.
- [ ] Build `server-deployments` from sanitized server Compose templates using environment placeholders only.
- [ ] Scan both repositories for credentials, private data, databases, PDFs, models, logs, and generated state.
- [ ] Commit and publish `server-deployments` on `main`.
- [ ] Clone both public repositories into disposable directories and verify expected files, visibility, commit identity, and absence of forbidden artifacts.
