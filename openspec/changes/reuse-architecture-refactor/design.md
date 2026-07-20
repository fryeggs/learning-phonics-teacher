# Design

## Invariants

1. Every existing frontend and backend test must retain the same result; the one
   known server-Nginx assertion remains a documented pre-existing mismatch.
2. `phonicsAPI`, Pinia store state/actions, and FastAPI response shapes remain
   source-compatible for all existing callers.
3. Word analysis preserves match order, current-sound selection, uncertainty,
   split-digraph positions, syllable hints, teacher steps, and spelling steps.
4. No database model, table, column, seed value, public route path/method, cookie,
   CORS, Compose, or Nginx setting changes in this refactor.
5. The production frontend build must remain successful and must not materially
   increase JavaScript/CSS output.

## Frontend boundaries

Shared phonics data contracts belong in `src/types/phonics.ts`; the learning
store imports and re-exports them so current imports continue to work. A small
`apiErrorMessage` utility accepts `unknown` and understands only the structural
Axios-shaped fields the UI needs. Stores and views use it instead of repeating
unsafe optional-property chains over `any`.

`createAsyncActionRunner` owns the repeated Pinia action lifecycle used by the
authentication and learning stores. It reference-counts visible work, preserves
the established `{ success, data?, error? }` result contract, and lets silent
authentication refreshes participate in latest-error ordering without toggling
the UI spinner. Each action still receives its own failure result, while an older
late failure cannot replace the shared error belonging to a newer action.

`createAuthIdentityState` is the single generation boundary for the Pinia user
identity. Login and startup refresh begin a replacement generation; logout and
password change invalidate it. Current-user reads, progress refreshes, and
profile writes may update cached identity only while their captured generation
is current, so a response arriving after logout cannot recreate the user. Logout
navigation runs in `finally`, preserving local sign-out even when server logout
fails.

The pure `createGenerationGuard` primitive is reused by identity state, the API
credential lifecycle, speech synthesis, and ordered human-recording playback.
Every local token establishment or clear advances the credential generation. A
shared refresh captures its starting generation and may write credentials only
if that generation remains current; logout clears locally before its network
request, while a superseded refresh neither restores the old token nor retries
an old request under a newer identity. Audio controls use the same primitive so
their async callbacks share one tested definition of current versus canceled.

`tokenExpiry.mjs` owns standards-compliant access-token expiry inspection. It
normalizes Base64URL (`-`/`_`), restores padding, decodes UTF-8 JSON, validates a
finite numeric `exp`, and fails closed for malformed input. The Axios request
interceptor reuses this synchronous pure function instead of directly passing a
JWT segment to `atob`, preventing valid URL-safe tokens from being mistaken for
near-expiry tokens and needlessly rotating on ordinary requests.

`browserStorage.ts` is the non-throwing JSON boundary shared by the optional user
cache and learner preferences. It preserves existing keys and JSON shapes, cleans
corrupt values, and converts blocked/quota storage failures into `null` or
`false`; cache persistence can therefore never turn a successful login, token
refresh, logout, or preference update into an application failure.

`AuthShell` owns only the shared responsive page/card/header and form-control
styling. Route-specific fields, validation, actions, messages, widths, and the
roomier recovery-page subtitle remain explicit inputs or slot content. The four
routes retain their original desktop widths, mobile one-column behavior, and
interactive controls.

`TemporaryPasswordForm` owns the ephemeral password value, the single 12-character
client-side rule, visibility toggle, submit/cancel controls, and responsive grid.
`AdminUsers.vue` reuses it for both an account-row reset and a pending recovery
request, while keeping account selection, API calls, saving state, and success
messages at route level. Failed API requests intentionally keep the keyed child
mounted with its entered value, matching the previous retry behavior.

The administrator page reuses `createGenerationGuard` independently for account
pages and password-recovery requests. Only the newest query may replace its list,
error, total, or loading state; page teardown invalidates both generations. A
late search, pagination, deletion refresh, or recovery refresh therefore cannot
restore an older projection or make a newer account request look finished.

Administrator mutations reuse one keyed `withAccountSaving` boundary backed by
an immutable `Set` projection. Duplicate writes for the same account are rejected,
while different-account operations retain independent loading and disabled state;
finishing one action removes only its own key. Status, role, password, recovery,
and deletion workflows therefore share the same concurrency and error policy.

`Rules.vue` owns query debouncing, API-store coordination, curriculum phase and
family filtering, and route-level layout. `WordAnalysisPanel` owns the complete
single-word explanation contract: semantic color segments, Chinese approximation,
IPA, read/write routines, syllable cue, uncertainty, and microphone practice.
`PhonicsRuleCard` owns one curriculum rule's truthful sound source, memory cue,
anchor word, microphone practice, and collapsible detail. Both components receive
typed domain data and the IPA-display preference as props; they do not fetch data
or mutate route state.

The learning store owns one atomic rule-lookup action for the active rule library:
rule search and whole-word analysis resolve together and commit only when both
belong to the latest query. A partial failure clears both projections instead of
combining one new response with stale data from the previous word. `Rules.vue`
retains debounce and display timing but no longer coordinates two API actions.

`PronunciationPractice` remains the single reusable microphone/recognition UI;
its temporary recording URL has one release boundary shared by replacement and
unmount cleanup. A delayed `MediaRecorder.onstop` clears captured chunks but may
not create a new Blob URL after disposal, preventing an unreachable local audio
resource from surviving component teardown.

`AudioPlayer` remains the single reusable whole-word and sentence speech control.
Its request generation invalidates an outstanding browser-voice lookup when the
learner cancels or the component unmounts. A late lookup therefore cannot start
speech after teardown, and a second click while loading cancels instead of
queuing a duplicate utterance.

`PhonemeAudio` remains the reusable ordered human-recording player. Each playlist
run has a request generation and audio-element identity; canceling detaches the
old element's handlers before pausing it. Late `play`, `playing`, `ended`, or
error outcomes therefore cannot reset, advance, or report an error over a newer
playlist, and a loading-state click consistently means cancel.

`PhonicsFamilyExplorer` owns the presentation of the two inverse family maps:
grapheme-to-sounds and sound-to-graphemes. It receives already grouped, typed
families and the IPA preference, performs no store or API work, and uses the
existing truthful human/anchor playback rules. Both card branches reuse one
`PhonicsFamilyExamples` list for keyed word, meaning, and whole-word playback.
`Rules.vue` retains mode selection and family derivation only, so the route no
longer owns family-card markup, audio controls, or their responsive grid CSS.

`Study.vue` owns foundation/session loading and persistence orchestration only.
`FoundationSoundLesson` owns the temporary listen, blend, spelling, repetition,
and recognition state for one keyed foundation sound. `StudyLessonShell` owns the
temporary answer, hint, elapsed-time, rendering, feedback, and pronunciation
interaction state for one keyed session item. `StudyCompletionCard` renders the
typed immutable completion summary. Each child emits typed learner intent; only
the route calls Pinia actions, so failed persistence retains the child's current
work. The active lesson component is reused for the whole session and resets only
its local answer, hint, and elapsed-time state when an item advances; a new
session remounts it cleanly. Shared event payloads live in `types/study.ts`.

`createStudySessionState` is the single write boundary for Pinia's active session,
item, feedback, pending-next, pending-completion, and completion-summary fields.
Start, restore, submit, continue, and end actions delegate their transitions to
it. A submit response is applied only when its captured session ID still matches
the active session, preventing late work from an abandoned session from mutating
a newer lesson. A null recovery response clears stale active/transient work while
preserving an already displayed completion summary. New and recovered sessions
return the same required `progress` shape, including the current correct-answer
count.
The state machine also owns a shared replacement generation for asynchronous
start and restore requests. Only the latest replacement may install a session;
manual ending and completion advance the same generation, so a late recovery or
start response cannot resurrect work the learner has already left.

`Progress.vue` renders only the certified learning-path projection and therefore
loads only that resource. The legacy progress action and API remain available for
compatible callers, but the route no longer issues an unused parallel request or
runs its backend projection queries on every progress-page visit.

`useAppUpdateMonitor` owns PWA build polling outside the navigation layout. It
checks only while the document is visible, permits one version request at a time,
rechecks when a hidden tab returns, and aborts its active request while removing
the timer and listener on teardown. `AppLayout` retains only the update banner and
refresh intent, so background tabs do not spend one request per minute and late
network work cannot mutate an unmounted layout.

## Backend boundaries

`PhonicsWordAnalyzer` owns the pure/query-backed analysis pipeline. It receives a
SQLAlchemy session, analyzes a normalized word, and exposes focused helper
methods. `PhonicsService.analyze_word` remains the public facade and delegates to
the analyzer. Repository-wide caller inspection found no production use of the
former private helper proxies, so focused tests now exercise the analyzer
directly and the facade no longer republishes analyzer internals.

`PhonicsProgressReader` owns read-only evidence certification and learning-path
projection. The facade still seeds data before delegation, while session writes,
daily activity, dashboard composition, and persistence remain in focused command
and projector services rather than the read model.
Skill evidence and learning-path projection now share one rule-evidence projector.
The learning path reads one ordered active-rule snapshot, passes it through the
rule, phase, and teacher-plan pure projection boundaries, and never queries the
same rules again while composing a response.

`PhonicsFoundationService` owns the cumulative eight-sound introduction map,
human-audio validation, quick-blend/word-chain projection, and the single
introduction-progress commit. `PhonicsService` keeps both public foundation entry
points and seed initialization before reads. The focused service imports neither
mastery progress nor skill evidence, preserving the rule that guided exposure
cannot certify learning. The facade constructs it only for foundation requests,
so curriculum search, analysis, sessions, and progress reads gain no per-request
object-allocation cost.

`PhonicsProgressWriter` is the write-side counterpart to
`PhonicsProgressReader`. A single writer is created only inside an answer
submission and persists word progress, direction-specific certification, and
daily activity. The pre-existing four commit boundaries remain unchanged:
progress, skill/certification evidence, daily activity, then session state.
Guided correct work still schedules early review and cannot increment independent
certification. Reader and writer share one pure `parse_word_id_set` function so
the compact evidence representation has one parser. A reusable `record_attempt`
entry point owns the comprehension exclusion and invokes those three existing
write steps in the same order, so callers cannot omit daily activity or count
story comprehension as phonics mastery.

`PhonicsLessonBuilder` owns the learner-facing projection of reviewed curriculum
data: sound maps, IPA/blend text, deterministic decoding choices, decodable-story
word help, answer normalization, and one-segment feedback. The starter,
answer-submission, evaluator, and recovery services reuse it only for their
respective lesson commands and share the facade-created analyzer. Focused tests
exercise the builder directly; the facade no longer republishes `_build_item`.
Unrelated curriculum/search/dashboard calls allocate nothing new.

One lesson-scoped `prepare` boundary now batches the target-rule metadata and the
small union of example words actually used by all decoding choices. Candidate
rules are loaded once and sorted with the previous type/distance/id policy in
Python, so adding more decoding items no longer repeats rule or word reads and
does not load every curriculum word. Legacy recovery batches all missing target
words before upgrading its JSON once. Story word help prepares the shared analyzer
once for all unique tokens; active rules and curated word rows are then reused by
each token analysis without changing the reviewed/heuristic distinction.

`PhonicsWordSelector` owns deterministic curriculum sampling and ordering for
diagnostic, teacher, adaptive, and review sessions. It receives the existing
read-only progress projector rather than calling the route-facing facade, which
keeps dependency direction acyclic. `start_session` constructs one selector only
after seed readiness and reuses it for the selected session mode; repair creates
one only when an independent exit check is actually needed. The ratios, due/weak
priority query, reviewed starter bank, focus/recall/transfer labels, and exact
ordering remain unchanged. Focused tests and the dashboard projector reuse the
selector directly instead of routing its private ordering helper through the
public facade. Rule collections whose words are traversed use eager batch loading,
eliminating the remaining diagnostic and starter-bank lazy-read loops.

`PhonicsDashboardProjector` owns the read-only learner and parent views: daily
mission, foundation status, due work, streak, weekly report, and unit progress.
The facade still guarantees seed readiness and supplies
the existing curriculum projection; the projector receives the shared progress
reader and never commits. This removes dashboard persistence models and helper
algorithms from the session facade while retaining the exact response document,
query count, and public entry points. It is constructed only for dashboard or
progress reads.

`PhonicsPronunciationService` owns the complete pronunciation-practice boundary:
course-word validation, normalized attempt persistence, its single commit, and
the latest/count summary. Both the public facade and dashboard projector reuse
it; the dashboard retains its compatibility method but no longer owns the
pronunciation model or query algorithm, and the session facade no longer mixes a
pronunciation write command into lesson orchestration.
The summary combines total and recognized counts in one portable aggregate and
reads the latest attempt separately, fixing its cost at two SELECTs for both
empty and populated learners.
The frontend store applies dashboard and write responses through one pure merge
policy. Because attempts are append-only, a projection with fewer total attempts
is stale and cannot replace the current summary; equal or greater totals remain
authoritative. This avoids both read-after-write rollback and the false
cancellation that request generations would cause when a newer write fails.
The same generic `mergeMonotonicProjection` also protects foundation status,
whose completed sounds never revert and whose exposure counts only increase.
Initial reads and completion writes therefore share one tested no-rollback rule
instead of maintaining separate request counters or domain-specific copies.

`PhonicsSessionEvaluator` owns two post-answer evaluation policies: selecting and
projecting one delayed, different-word, no-hint repair check; and summarizing
independent work, guided retries, repaired errors, and unresolved errors. It
reuses `PhonicsWordSelector` and the current `PhonicsLessonBuilder`, never writes
progress or commits, and is instantiated only when an error actually starts a
repair. Completion summary calculation is static, so ordinary correct answers
that have not ended a session gain no allocation. Reusable evaluator methods now
own independent-check messaging and the bounded repair-list insertion policy.
`PhonicsAnswerSubmissionService` composes that evaluator with the lesson builder
and progress writer as one complete command. It owns active-session lookup,
normalization/scoring, answer-record projection, the established evidence-write
order, session index/status mutation, response projection, and every transaction
boundary. The public facade retains only its stable `submit_answer` entry point,
so another adapter cannot reuse only part of the write workflow and accidentally
omit repair or persistence behavior.

`PhonicsSessionStarter` owns the complete write command that begins a lesson:
mode-specific word selection, prepared item/story projection, response metadata,
active-session abandonment, row creation, and the existing single commit. The
public facade still ensures seed readiness and preserves its method signature,
but delegates the command as one unit so selection, projection, and persistence
cannot drift across adapters or be partially reused without its transaction.

`PhonicsSessionRecoveryService` owns active-session persistence reads, response
projection, and the one compatibility upgrade for legacy decoding choices. Both
current-session restoration and internal active-item inspection reuse it, leaving
the public facade independent of the session ORM model, JSON serialization, and
schema-readiness infrastructure while retaining the existing methods and upgrade
commit boundary.

`PhonicsSessionRepository` is the single ORM and JSON boundary shared by start,
submission, and recovery. It provides explicit user-scoped submission lookup,
latest-user recovery, internal ID lookup, and the invariant-preserving operation
that abandons prior work while staging its replacement. It never commits: the
starter retains its one commit, answer submission retains its four established
commits, and recovery retains the legacy-upgrade commit only when data changes.

`PhonicsCurriculumCatalog` owns reference-data table readiness, reviewed seed
synchronization, progress-aware stale-word cleanup, unit projection, and search.
Both application startup and `PhonicsService` reuse it, so startup no longer
constructs unrelated analysis and progress collaborators merely to refresh the
catalog. The bind-level weak cache and the single forced-refresh commit move with
the seed lifecycle. Curriculum and search queries use `selectinload` for rule
words, reducing the complete read from one rule query plus one lazy query per
rule to two bounded queries without changing projected JSON or word order.

Database schema readiness now belongs to the database infrastructure layer.
Startup, curriculum seeding, and active-session restoration reuse one locked,
weakly keyed per-engine boundary, so additive table creation remains available
for fresh databases without repeating DDL inspection on every restore request or
twice during startup. Dropping tables explicitly invalidates that readiness mark.

`PasswordSecurity` owns bcrypt hashing, verification, and password-version
derivation. `TokenCodec` owns only JWT claims, expiry, signing, and validation.
`AuthSessionService` owns database-backed login sessions, refresh rotation,
revocation, and authentication audit writes. `UserService` remains the stable
route-facing facade and keeps account/profile/recovery/admin coordination; its
existing static and instance entry points delegate to the focused runtime.

Transaction boundaries remain unchanged: login/session creation, refresh
rotation, logout, failed-login audit, public session revocation, password change,
password recovery, and administrator reset each retain their current commit
points. Pending helpers never commit independently when they participate in a
larger password transaction.

`UserRepository` owns the exact-ID, username, case-insensitive email, normalized
identifier, and exclusion-aware uniqueness queries shared by all account
workflows. `PasswordRecoveryService` owns reset-request expiry, token-at-rest
hashing, one-time consumption, and successful-reset coordination.
`UserAdministrationService` owns privileged profile mutation, password reset,
and transactional deletion of user-owned records. The facade creates recovery
and administration coordinators only for those uncommon workflows, avoiding
extra allocations on ordinary login and token validation requests.

The administrator route is an HTTP adapter only: self-protection and HTTP status
translation remain at the boundary, while `UserAdministrationService` owns
search/paging, unresolved recovery queries, privileged mutation, and deletion.
Disabling an account always revokes its sessions from inside the reusable service,
so a future non-route caller cannot omit that security consequence. The established
two commits—account state first, session revocation/audit second—remain exact.
All three password-changing paths reuse one pending `stage_password_change`
operation for policy validation, hashing, session revocation, recovery-request
resolution, and audit staging; the route-specific caller remains responsible for
the single final commit.

## Risk controls

- Capture test/build/static-check baselines before editing.
- Add direct tests for the extracted utility and analyzer boundary.
- Compare representative word-analysis JSON before and after extraction.
- Compare populated evidence/path JSON before and after extraction.
- Exercise all four authentication routes at desktop and phone widths, including
  password visibility and token-backed reset-form rendering.
- Compare the rule-library default list, `claude` analysis, detail expansion, and
  responsive geometry before and after component extraction.
- Compare the foundation and formal study flows at desktop and phone widths,
  including exact visible content, disabled controls, and horizontal overflow.
- Compare the complete OpenAPI document hash and repeated access-token validation
  timing before and after authentication-runtime extraction.
- Directly prove that recovery requests follow the expected state transitions and
  that an injected parent-delete failure rolls back every earlier cascade delete.
- Exercise administrator paging and recovery queries directly, prove a service-level
  disable revokes sessions with the expected audit and two commits, and use a real
  browser to check the shared temporary-password form, short-value warning, cancel,
  desktop geometry, overflow, and runtime logs without performing a reset.
- Compare focused foundation-service output with the public facade and prove its
  completion write remains visible without creating mastery or skill evidence.
- Exercise the writer directly for guided work, assert the existing four answer
  commit points, and re-run retention, hint, evidence, dashboard, and story tests.
- Compare Builder output with the facade's item contract and with feedback returned
  by a real submission; cover story help, sound roles, choices, and repair flows.
- Compare selector output exactly with persisted diagnostic, teacher, and adaptive
  session items; retain weak-word, starter-bank, transfer, and retention tests.
- Compare the full normalized dashboard/progress/pronunciation document and SQL
  query counts before and after extraction; assert projector reads never commit.
- Compare an evaluator-built repair item with the item persisted by a real wrong
  answer and compare its summary with a real completed-session response.
- Compare the complete curriculum and search documents before/after catalog
  extraction; assert cached/forced commit counts and the two-query read ceiling.
- Compare both family modes by semantic DOM, card counts, first-card content,
  grid geometry, viewport screenshots, and horizontal-overflow state.
- Run the full frontend suite, production build, full backend suite, and a
  repeated word-analysis timing check before accepting the slice.

## Rollback

All work stays in the isolated `refactor/reuse-architecture-20260719` worktree.
Discarding that worktree restores the backed-up `a04f1f8` version; no persisted
data or deployed service is touched.
