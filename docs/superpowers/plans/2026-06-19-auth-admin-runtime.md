# Auth, Admin, and Runtime Recovery Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Remove contradictory authenticated UI, add a protected multi-account administrator console, and restore a complete local frontend/backend runtime.

**Architecture:** Keep the existing Vue/Pinia/FastAPI structure. Add focused admin schemas/routes and one admin view, enforce authorization on the server, and use route guards for authenticated-root behavior. Preserve the existing Vite proxy contract.

**Tech Stack:** Vue 3, TypeScript, Pinia, Element Plus, FastAPI, SQLAlchemy, SQLite, pytest, Node test runner.

---

### Task 1: Authentication-state routing

**Files:** `frontend/src/main.ts`, `frontend/src/router/index.ts`, `frontend/tests/admin-console.test.mjs`

- [ ] Add a failing source contract test for authenticated root redirection and auth initialization order.
- [ ] Run the focused frontend test and confirm the expected failure.
- [ ] Initialize auth before router installation and redirect authenticated `/` visits.
- [ ] Re-run the focused test.

### Task 2: Administrator API

**Files:** `backend/app/schemas/user.py`, `backend/app/services/user_service.py`, `backend/app/routes/admin.py`, `backend/app/routes/auth.py`, `backend/tests/test_admin_api.py`

- [ ] Add failing tests for admin-only list/search, self-protection, activation, role changes, password reset, and inactive login rejection.
- [ ] Run the focused tests and confirm failures are caused by missing behavior.
- [ ] Add paginated admin responses and protected mutation endpoints.
- [ ] Reject inactive users during login.
- [ ] Re-run focused tests.

### Task 3: Administrator console

**Files:** `frontend/src/services/api.ts`, `frontend/src/stores/auth.ts`, `frontend/src/router/index.ts`, `frontend/src/components/AppLayout.vue`, `frontend/src/views/AdminUsers.vue`, `frontend/src/main.ts`, `frontend/tests/admin-console.test.mjs`

- [ ] Add failing tests for admin role typing, guarded route, visible admin navigation, and all management actions.
- [ ] Run the focused test and confirm failure.
- [ ] Implement the API client and Chinese account-management table.
- [ ] Register required Element Plus components and expose the menu only to admins.
- [ ] Re-run focused frontend tests and type checking.

### Task 4: Runtime and regression verification

**Files:** `start_dev.sh`, `README.md`, `openspec/changes/phonics-english-teacher/tasks.md`

- [ ] Make startup health checks explicit and fail clearly when either service is unavailable.
- [ ] Run all backend tests.
- [ ] Run all frontend tests and production build.
- [ ] Validate OpenSpec and diff whitespace.
- [ ] Verify `8018/health`, `5174`, authenticated admin access, and the rule-library API in a browser-capable host environment.

