# Admin Account Deletion And Server Publication Design

## Scope

This change adds permanent account deletion to the existing administrator console and publishes reproducible, sanitized source derived from the running server deployment. It does not add learner self-deletion, expose runtime data, or copy third-party container source code.

## Account deletion

Administrators receive a `DELETE /api/admin/users/{user_id}` endpoint. The endpoint rejects non-administrators, missing users, and deletion of the currently authenticated administrator. A deletion runs in one database transaction and removes all rows owned by the target user from legacy learning records, game records, phonics progress, skill evidence, certification evidence, daily activity, introduction progress, study sessions, and pronunciation attempts before deleting the account.

Because SQLite may reuse a deleted integer primary key, access and refresh tokens must match both the stored user ID and the token subject username. An old token from a deleted account is rejected even if a later account receives the same numeric ID.

The account-management page adds a destructive button for every non-self account. Selecting it opens a prompt that requires the administrator to type the exact username. A successful deletion closes any password-reset state for that account, refreshes the current result page, and reports success. API errors leave the list unchanged and display the server error.

## Publication boundary

`fryeggs/learning-phonics-teacher` contains the sanitized Learning source, tests, Docker definitions, OpenSpec material, and documentation. It excludes `.env`, secrets, SQLite databases, backups, caches, dependency directories, private PDFs, debug-token pages, and third-party MP3 files.

`fryeggs/server-deployments` contains sanitized Compose templates and operational documentation for the server's running Learning, LiteLLM, Ollama/llama.cpp, Qdrant, and Sub2API stack. It references upstream images rather than claiming their source. Every credential is represented by an environment variable and `.env.example` contains placeholders only.

## Verification

Backend tests prove authorization, self-protection, not-found behavior, and deletion of every dependent user-data table. Frontend tests prove the API client, exact-username confirmation, self-protection, and refresh behavior. Full backend/frontend tests, production build, OpenSpec validation, secret scanning, clean-clone checks, Docker deployment checks, server backup, project-only redeployment, HTTP checks, and browser verification are required before publication.
