# Proposal: behavior-preserving reuse and architecture refactor

## Goal

Reduce duplicated frontend infrastructure and split the oversized phonics service
into explicit reusable responsibilities without changing any learner-visible
behavior, public API payload, persisted data, deployment setting, or runtime
dependency.

## Scope

- Centralize extraction of user-facing API errors behind a typed utility.
- Reuse one concurrency-safe asynchronous action runner across authentication and
  learning stores so loading and latest-error semantics cannot drift.
- Move shared phonics domain contracts out of the Pinia implementation module.
- Reuse one responsive authentication shell across login, registration, and
  password-recovery routes while preserving each page's dimensions and content.
- Reduce the rule-library route to search, filtering, and layout orchestration by
  extracting reusable word-analysis and phonics-rule teaching components.
- Reduce the study route to session and persistence orchestration by extracting
  reusable foundation-sound, active-lesson, and completion-summary components.
- Move Pinia study-session transitions into one focused state machine so stale
  responses and newly added transient fields cannot diverge across actions.
- Extract word-analysis responsibilities from `PhonicsService` behind a focused
  service that can be tested and reused independently.
- Extract read-only certification evidence and teaching-path projections from
  the session-oriented `PhonicsService` facade.
- Extract guided starter-sound status and completion writes from the same facade
  without allowing introduction practice to become mastery evidence.
- Pair the read-only progress projection with a focused write-side service for
  answer progress, independent certification, review timing, and daily activity.
- Extract the learner-facing lesson projection layer for sound maps, decoding
  choices, story word help, answer normalization, and focused correction.
- Extract diagnostic sampling, teacher focus/recall/transfer composition, weak
  word priority, and starter-bank ordering into one reusable selection policy.
- Extract dashboard, curriculum-progress, weekly-report, streak, and pronunciation
  read models into one side-effect-free projector.
- Extract delayed different-word repair checks and evidence-aware completion
  summaries from the transaction-oriented session facade.
- Extract curriculum synchronization, grouping, and search into a catalog reused
  by application startup and the route-facing facade; remove rule-word N+1 reads.
- Extract the two active rule-family browsing modes into one reusable explorer
  and share one keyed example-list component across both directions.
- Extract password primitives, JWT encoding/validation, revocable sessions, and
  authentication audit writes from the account-oriented `UserService` facade.
- Centralize user identity queries and separate password-recovery and privileged
  account lifecycle workflows while retaining the same `UserService` facade.
- Move administrator paging, unresolved-recovery queries, status/role mutation,
  and disable-session policy behind that account lifecycle boundary; reuse one
  temporary-password interaction for both administrator reset entry points.
- Remove static-analysis noise in touched active code by replacing unbounded
  `any` values with narrow structural types.
- Preserve the existing Vue routes, FastAPI routes, database schema, teaching
  sequence, scoring rules, session state, authentication behavior, and build
  output semantics.

## Non-goals

- No visual redesign, lesson-content change, schema migration, dependency
  upgrade, native-app packaging, deployment, container restart, account change,
  network change, deletion of legacy files, commit, or push.
