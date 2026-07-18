## Context

The existing app is a Chinese character learning platform. It has useful scaffolding: FastAPI routes, SQLAlchemy models, SQLite persistence, authentication, study sessions, spaced-repetition style progress, Vue 3 frontend pages, Pinia stores, and Vite build tooling. The current domain is tightly bound to Hanzi concepts through names and behavior such as `Character`, `pinyin`, `stroke_count`, `radical`, `sentences`, and Hanzi-specific learning tips.

The target product is an English phonics teacher. The learner should be guided from printed English words to sounds and from heard/spoken words back to spelling. The referenced PDFs provide a practical course sequence: consonants, short vowels, long vowels, split digraphs, vowel teams, and R-controlled vowels. The MVP must convert the main app into an English phonics learning experience rather than merely changing surface text.

## Goals / Non-Goals

**Goals:**

- Provide a structured phonics curriculum with rule metadata, grapheme/phoneme mappings, example words, decoding steps, spelling prompts, and common-error hints.
- Provide teacher-guided study sessions that ask the learner to decode, encode, identify rules, and review weak items.
- Preserve login, local storage of progress, spaced review, and the broad frontend/backend app shape.
- Replace the primary UI language and API surface used by the frontend with English phonics concepts.
- Produce fresh backend tests and frontend build/runtime verification evidence.

**Non-Goals:**

- No speech recognition or microphone scoring in the MVP.
- No paid text-to-speech, AI model API, external dictionary API, or network-only dependency.
- No guarantee of full English orthography coverage in the MVP; the first release focuses on the natural phonics sequence from the PDFs.
- No automatic import of the PDF binary content into the app at runtime. The course seed data will be curated into structured source files.

## Decisions

1. **Use new phonics domain modules instead of stretching Hanzi models.**
   - Decision: Add `PhonicsRule`, `PhonicsWord`, and `PhonicsProgress` style models/services and expose `/api/phonics/*` routes. Existing Hanzi code can remain in place during the transition but will not drive the main UI.
   - Rationale: A word can map to multiple graphemes and rules, while a Hanzi row has fields such as strokes and radicals that become misleading if reused.
   - Alternative considered: Rename `characters` to generic `learning_items`. This would reduce files touched but would preserve mismatched fields and make future spelling/phoneme logic harder.

2. **Seed course data from versioned Python source.**
   - Decision: Store curated rules and words in a backend seed module that can populate SQLite idempotently at startup or via tests.
   - Rationale: The PDFs are learning references, but the app needs normalized rules, graphemes, phonemes, examples, decoding steps, and hints.
   - Alternative considered: Parse PDFs dynamically. This is brittle because two PDFs are encrypted/scanned and extraction quality varies.

3. **Keep sessions server-managed for MVP.**
   - Decision: Reuse the current in-memory session pattern for active sessions while persisting progress after answers.
   - Rationale: This matches the existing app and keeps the first useful version small.
   - Alternative considered: Persist every active session in SQLite. Better for long-lived production sessions, but not necessary for the local learning MVP.

4. **Make the teacher loop explicit in API responses.**
   - Decision: Each study item response includes prompt text, expected answer, teacher explanation, decoding steps, spelling hint, and common mistakes.
   - Rationale: The user's goal is not just supervision; the app must guide the learner through the reasoning.
   - Alternative considered: Let the frontend assemble guidance from raw rule fields. That duplicates teaching logic and makes tests weaker.

5. **Use browser speech synthesis only as optional audio support.**
   - Decision: Frontend can read words/rules using Web Speech API when available, but learning correctness is based on typed/selected answers.
   - Rationale: This avoids paid services and avoids fragile microphone scoring while still supporting listen-and-spell practice.
   - Alternative considered: Integrate external TTS/STT. This would add accounts, cost, and high-risk setup.

## Risks / Trade-offs

- Existing build has historical TypeScript errors -> The frontend refactor will replace or simplify the affected pages used by the main flow and must end with a fresh successful build.
- Existing backend tests are partly broken because `backend/test_api.py` lacks a `token` fixture -> New tests will target the phonics services/routes directly and the old broken test file will not be used as proof of success unless repaired.
- Domain transition touches many labels and imports -> Keep compatibility code where cheap, but route the main user experience through new phonics APIs.
- English phonics has exceptions -> The MVP will label tricky words and focus on decodable examples at the learner's current code level.
- SQLite schema migration in an existing local database can be fragile -> Use idempotent table creation/seed behavior and avoid destructive deletion of existing Hanzi tables.

## Migration Plan

1. Add new phonics tables and seed data without dropping existing Hanzi tables.
2. Add phonics services and routes; register them in FastAPI.
3. Add tests for seed data, rule lookup, study session creation, answer feedback, and progress updates.
4. Refactor frontend API/store/router/pages to make phonics the main product experience.
5. Update docs and startup text.
6. Verify backend tests, frontend build, backend health/API calls, and browser access.

Rollback strategy: since changes are isolated in a new branch/worktree and add new tables/routes, rollback is removing the branch or reverting the phonics commits. Existing original checkout and unrelated user files are not modified.

## Open Questions

- None blocking. The user has granted approval to proceed autonomously until the final goal is met.

## Diagnostic Mastery Extension

The next milestone measures learning instead of inferring it from app usage. A diagnostic session samples rules across the ordered curriculum and alternates two observable skills: decoding (identify the sound represented by the target grapheme in a printed word) and encoding (hear a word and type its spelling). Evidence is stored separately by learner, rule, and skill mode so a rule is only considered secure when both directions are demonstrated.

The learning path remains local and deterministic. It does not use microphone scoring or an external AI service. The teacher plan selects the earliest unsecured prerequisite, prioritizes weak/due evidence, explains why that rule comes next, and reports unit readiness and unlock state. This is preferred over a single quiz percentage because one score cannot distinguish “can read” from “can spell”; microphone recognition remains a future optional enhancement because its reliability and privacy costs are not justified for the local core loop.

## Professional Certification And Chinese Interface

Passing software tests never implies that the learner can read or spell unseen words. A rule may be certified only when both decoding and encoding contain unprompted evidence, at least two different words, repeated correct answers, and a correct delayed review on another day. The UI reports intermediate states such as learning, independent practice, transfer pending, and retention due; only the complete evidence chain may display mastered. Diagnostic results place the learner but do not certify mastery by themselves.

All product navigation, instructions, teacher explanations, feedback, progress labels, and account screens use Chinese. English remains visible only where it is the learning object, including words, graphemes, phonemes, and unavoidable language examples.

## Listening And Pronunciation Practice

Every visible learning word provides an English speech-synthesis control so the learner can hear a reference pronunciation. Decoding items also provide a microphone-based read-aloud check using the browser's English speech-recognition capability. The check reports the recognized transcript and whether it exactly matches the target word, requires repeated attempts for confidence, and clearly states that recognition is evidence of intelligibility rather than a phoneme-level accent score. Unsupported browsers and denied microphone permission receive actionable Chinese messages without blocking the rest of the course.

Learners who cannot yet read the target word receive an explicit listen-then-repeat sequence inside the same practice panel: normal-speed reference, slow reference, then microphone practice. These are visible text commands rather than unlabeled icon discovery, and listening remains guidance rather than independent assessment evidence.

## Complete Sound Mapping And Intelligible Reference Audio

The original audio control selected the first exact `en-US` browser voice. On the target Mac that voice is `Albert`, a novelty voice, so the output is not an intelligible pronunciation model. Voice selection must wait for the browser voice list, reject known novelty/effect voices, and rank clear US English voices such as Samantha or a browser-provided natural US English voice. The UI must report failure in Chinese and must never silently fall back to a known effect voice.

Every taught word must expose a complete grapheme-to-phoneme map rather than only isolating the lesson's target grapheme. For example, `pat` is represented as `p -> /p/`, `a -> /æ/`, `t -> /t/`, followed by blending `/p/ /æ/ /t/ -> pat`. Each segment is classified as vowel, consonant, vowel team, consonant team, silent, or irregular. The visible notation uses IPA for sounds; pronunciation-friendly Chinese guidance may supplement IPA but may not replace it with pseudo-phonetic spellings such as `/sh/` or `/ay/`.

The foundation explanation distinguishes letters from sounds: English has five primary vowel letters (`a e i o u`), `y` can function as a vowel, and English has roughly 44 phonemes depending on accent and analysis. A grapheme may contain one or more letters, so `sh`, `igh`, and `a_e` are taught as spelling units when they encode one sound. Full-map generation must mark unresolved or ambiguous segments honestly instead of presenting a guess as certain.

## Beginner-first Rule Library

The rule library must behave like a teacher, not a reference table. Its default navigation uses four learner-facing stages: single-letter sounds, common letter teams, vowel changes, and special/irregular patterns. Technical unit names such as short vowel, split digraph, and R-controlled vowel remain available only as secondary labels.

Every rule provides a dedicated sound recording for the phoneme or taught sound sequence. The recording is generated from phoneme input with the same clear US teaching voice used for word audio; the interface never asks text-to-speech to pronounce an IPA symbol as text. Each rule card follows one repeated pattern: hear the sound, read one plain-Chinese memory cue, hear an anchor word, and imitate the sound three times. A four-step decoding method stays visible: find letter teams, say one sound per code, blend left to right, and mark irregular parts for whole-word memory.

## Reviewed Human Phoneme Audio

The macOS phoneme-code generator is not an acceptable teaching source: successful file generation proves only technical playback, not phonetic accuracy. Core consonants, short vowels, long vowels, and common digraph/diphthong sounds must use reviewed human teaching recordings. Each bundled recording must retain a source URL, author/organization, and reuse notice.

Rules without a reviewed standalone recording must return no standalone-audio URL. The interface must state that the learner should use the clear anchor-word recording for that rule; it must never silently fall back to the former synthesized clip. This intentionally favors honest partial coverage over teaching an inaccurate sound. The target accent remains broad American English, and dialect-dependent sounds must be labeled rather than presented as universal.

## Learner Settings And Account Safety

The authenticated learner needs a visible Chinese settings center instead of a read-only profile hidden in the user menu. The settings center supports editing the learner's display name, email, and age; changing the password only after checking the current password; and storing local pronunciation preferences that immediately affect word playback. Self-service profile updates must never allow learners to change administrative flags, activation state, or their own course level.

Settings are intentionally learner-scoped. This milestone does not add a multi-user administration console or destructive account deletion. Those operations need separate authorization and recovery design and are not required for a local personal tutor.

## Adjusted PDF Sound-Family Reference

The newly supplied `英语--自然拼读-调整(1).pdf` is a scanned sound-family notebook. Its useful teaching structure is a bidirectional map: start from a spelling and compare its possible sounds, or start from a sound and compare the spellings and example words that can represent it. The project adopts that navigational structure as a generated sound-family view backed by the existing reviewed curriculum data and Chinese meanings.

The PDF is not a pronunciation authority. It contains legacy/non-American IPA conventions, some inconsistent transcriptions, and malformed pages after the usable content. The application therefore does not copy its IPA or audio claims. Existing structured rules, reviewed human recordings, and explicitly marked ambiguity remain authoritative.

## Recoverable Teacher Loop

An unfinished teacher session must survive a page refresh and a backend process restart. Session items, position, submitted answers, score, owner, and status are persisted in SQLite. The API exposes only the current learner's active session, rejects cross-account access, and marks completed sessions instead of relying on process memory.

Microphone recognition remains an intelligibility check, not phoneme-level scoring. Each completed browser recognition attempt is stored as pronunciation evidence with target word, recognized transcript, pass/fail result, and timestamp. These attempts appear in learning summaries but never increment decoding, encoding, retention, or mastery certification by themselves.

The learner's daily target must affect actual teaching behavior. The existing local preference is interpreted as daily practice questions, sent to the dashboard as a bounded target, used for remaining-work calculations, and used as the default teacher-session size. This keeps the local personal tutor simple without adding a database migration solely for a device preference.

## Beginner-Friendly Decoding Choices

Decoding practice must assess print-to-sound knowledge without requiring a beginner to type IPA characters. Every decoding item returns exactly three sound choices: the correct phoneme and two plausible distractors from nearby active curriculum rules. Each choice includes a representative word and Chinese meaning. The correct choice is never identified by order, and the representative word should differ from the current target word when the rule provides another example.

When a choice has reviewed standalone human audio, the learner can play that sound directly. Otherwise the choice explicitly uses its representative word as the listening anchor. IPA remains visible as precise sound notation, but selecting it requires only a click. Encoding items continue to require typed whole-word spelling, so the two directions remain independently observable. Whole-word microphone recognition remains supplementary intelligibility evidence and does not replace the decoding choice result.

## Engineering Health

The maintained backend uses SQLAlchemy 2 and Pydantic 2 APIs directly so project code produces no framework-deprecation warnings. Third-party warnings are reported separately rather than hidden. The frontend registers only the Element Plus components actually used by the application and relies on local icon imports, reducing the production JavaScript payload without changing the visible Chinese interface or adding a build-time plugin.

## Non-Stalling Teacher Progression

The teacher completes one rule's independent decoding, encoding, and transfer work before moving forward, but a same-day retention wait must not trap the learner on that rule. Within the current unit, the plan first selects retention evidence that has become due on a later date, then the earliest rule still needing independent or transfer practice, and only falls back to same-day retention practice when no other rule is teachable. The plan explains whether the learner is learning, transferring, reviewing across days, or waiting for tomorrow.

## Authentication Consistency And Multi-Account Administration

An authenticated learner must never see public login or account-creation calls to action inside the authenticated shell. Authenticated visits to the root route go directly to the learning dashboard, while unauthenticated visits retain the public entry page.

Administrator accounts receive a dedicated Chinese account-management console. Server-side authorization remains authoritative. Administrators can search and page through users, activate or deactivate accounts, grant or revoke administrator status, and issue a new temporary password. Self-demotion, self-deactivation, and administrator reset of their own password are rejected. Disabled accounts cannot log in. Learner settings remain self-service and cannot change role or activation fields.

## Audible Pronunciation And Cumulative Progression

Every visible pronunciation label must have an adjacent playback action. Reviewed atomic sounds use one human recording; explicitly decomposable sound sequences play their reviewed atomic recordings in order; unsupported standalone sounds use an honestly labeled representative-word recording. Tricky-word transcriptions are whole-word pronunciation, not phonemes, and must be presented and played as whole words.

The teaching path follows systematic synthetic phonics rather than spelling-pattern length. It starts with a small productive set of consonant and short-vowel correspondences and immediately teaches left-to-right blending for reading and phoneme segmentation for spelling. New correspondences are added cumulatively from simple to complex: remaining short vowels, consonant teams and adjacent consonants, long-vowel structures, complex vowels, then endings and gradually introduced irregular words. Longest-match remains a word-analysis strategy for recognizing multi-letter graphemes, not the order in which rules are taught.

## Docker-First Server Deployment

Production deployment uses a reproducible Docker image and Compose configuration. The application container does not claim host ports 80 or 443 directly. Before deployment, a read-only server audit inventories existing containers, listeners, reverse-proxy configuration, Docker networks, domains, volumes, and Tailscale state. The final Compose port, network attachment, persistent SQLite volume, health check, backup path, and reverse-proxy route are chosen from that evidence.

Deployment must preserve the existing server web applications and network reachability. Tailscale, DNS, proxy, firewall, and existing service changes require a separate concrete impact statement and current authorization before execution. SQLite and uploaded/local learning data use persistent volumes and receive a verified backup-and-restore procedure before the first upgrade.

The audited server cannot pass traffic between containers on its Docker bridge network even though embedded DNS resolves service names. A server-only Compose file therefore runs the two Learning containers in host network mode: FastAPI binds only `127.0.0.1:18089`, and Nginx binds only `127.0.0.1:8088` and proxies to that loopback backend. This exception is isolated to the Learning project and does not modify Docker daemon settings, firewall rules, DNS, Tailscale, the system Nginx service, or any unrelated container.

## Installable PWA Boundaries

The frontend ships a Chinese manifest and a native service worker without adding a runtime dependency. The service worker precaches the application shell, serves navigation requests from the cached shell when the network is unavailable, and uses cache-first handling for versioned static assets and reviewed same-origin audio after those resources have been loaded once. `/api/`, authentication, account administration, learning decisions, progress writes, and microphone recognition remain online-only and are never synthesized from stale cache.

A newly installed worker downloads a complete versioned cache before activation, removes only obsolete Learning caches during activation, and takes control on the next normal navigation. Failed API requests remain explicit failures so the interface never claims the FastAPI tutor works fully offline. Reconnection returns API traffic directly to the network without requiring cache deletion.

## Foundation Sound Introduction

The first productive set `s a t p i n m d` is introduced as a cohort before word-level certification. Each introduction lesson plays the reviewed standalone human sound, plays an anchor word, and asks for three guided repetitions. The completion action is available only after sound playback begins and is persisted per learner and rule.

Introduction progress is guidance evidence only. It never increments decoding, encoding, transfer, retention, or mastery counters. Once all eight sounds are introduced, the teacher moves to cumulative word-level reading and spelling practice using only the introduced code.

## Runtime Secrets And Recoverable Data

Production refuses to start without an explicit strong JWT secret. Development creates a stable random secret with owner-only permissions in the persistent data directory. Secret values never appear in source, logs, API responses, or version control; replacing the historical source key invalidates existing login tokens on the next backend restart.

SQLite backups use the online backup API and pass an integrity check before being accepted. Restore requires the application to be stopped, validates the candidate database, and preserves a pre-restore copy. Docker deployment mounts database and backup paths as persistent storage and must pass a disposable backup/restore rehearsal before server rollout.

## Retired Legacy API Surface

The production application exposes only authentication, learner settings, administrator account management, and phonics teaching routes. Historical Hanzi, generic study, test, progress, achievement, hard-delete, and recycle-bin endpoints are not registered and have no frontend clients. Account administration uses explicit activate/deactivate, role assignment, and password-reset operations instead of destructive deletion or ambiguous toggle actions.

## Semantic Whole-Word Segmentation

The visible whole word uses the reviewed sound map as its source of truth. Color represents the current sound unit's teaching role rather than a literal `a e i o u` letter test: vowel, vowel team, consonant, consonant team, fixed ending, silent letter, irregular part, or unknown. Color is always paired with a distinct underline style, a Chinese legend, and an accessible text description. Discontiguous split digraph endpoints share a group number.

Known curriculum words use their versioned curated segmentation. Rule-based analysis is a fallback only for unseen words and is always labeled for review even when every letter matches a known grapheme; grapheme coverage is not evidence that the chosen pronunciation is correct. This change is additive, does not alter the database schema or mastery evidence, and preserves hidden spelling during encoding prompts.
