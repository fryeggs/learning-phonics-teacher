## 1. Backend Phonics Domain

- [x] 1.1 Add backend tests for phonics seed data, curriculum listing, rule search, study sessions, answer feedback, and progress summaries.
- [x] 1.2 Add SQLAlchemy models for phonics rules, phonics words, and phonics learning progress without deleting existing Hanzi tables.
- [x] 1.3 Add curated phonics seed data covering consonants, short vowels, long vowels, split digraphs, vowel teams, and R-controlled vowels.
- [x] 1.4 Add phonics services for curriculum retrieval, search, adaptive item selection, answer checking, teacher feedback, and progress updates.
- [x] 1.5 Add `/api/phonics/*` FastAPI routes and register them in `app/main.py`.
- [x] 1.6 Update backend app metadata and health/root messaging to reflect English phonics learning.
- [x] 1.7 Add word analysis service and API for decoding arbitrary learner-entered English words with known rules.

## 2. Frontend Phonics Experience

- [x] 2.1 Add frontend API types and methods for phonics curriculum, rule search, study sessions, answer submission, dashboard, and progress.
- [x] 2.2 Replace the main learning store behavior with phonics session state, teacher feedback, progress, and recommendations.
- [x] 2.3 Refactor layout, navigation, home, dashboard, study, rules library, and progress pages into an English phonics teacher experience.
- [x] 2.4 Fix existing frontend build blockers encountered in the baseline build.
- [x] 2.5 Preserve responsive layout and browser speech synthesis support without requiring microphone access.
- [x] 2.6 Add a rule-library word analyzer panel with reading and spelling guidance.

## 3. Documentation And Migration

- [x] 3.1 Update README and local startup docs for the English phonics teacher app.
- [x] 3.2 Add a focused implementation plan under `docs/superpowers/plans`.
- [x] 3.3 Keep OpenSpec artifacts valid and aligned with implemented behavior.

## 4. Verification

- [x] 4.1 Run backend phonics tests and confirm passing output.
- [x] 4.2 Run frontend production build and confirm passing output.
- [x] 4.3 Start the backend and verify health, curriculum, session start, answer submission, and progress endpoints.
- [x] 4.4 Start the frontend and verify the app is reachable in a browser with the phonics study flow visible.
- [x] 4.5 Review git diff to confirm changes are scoped to the phonics conversion and do not expose credentials.

## 5. Completion Audit Expansion

- [x] 5.1 Expand the curriculum beyond the PDF sequence with consonant digraphs, alternate vowel spellings, silent-letter patterns, endings, and explicit tricky words.
- [x] 5.2 Make seed synchronization update corrected curriculum records in existing databases.
- [x] 5.3 Return ambiguity, coverage, and tricky-word guidance from word analysis without presenting guesses as certainty.
- [x] 5.4 Prioritize weak and due items in adaptive sessions instead of repeatedly selecting only the first lessons.
- [x] 5.5 Track daily attempts, study streaks, and a concrete teacher-generated daily plan.
- [x] 5.6 Hide spelling answers until submission while preserving audio and optional phonics scaffolding.
- [x] 5.7 Add regression tests and repeat backend, frontend, API, and browser verification.

## 6. Diagnostic Mastery And Guided Path

- [x] 6.1 Add failing tests for mixed diagnostic sessions, decoding answers, and separate decoding/encoding evidence.
- [x] 6.2 Add persistent skill-evidence records and update them after every answer.
- [x] 6.3 Add diagnostic item selection across curriculum units and mode-aware prompts/answers.
- [x] 6.4 Add learning-path readiness, unit unlock state, and an evidence-based teacher plan.
- [x] 6.5 Expose diagnostic and learning-path APIs.
- [x] 6.6 Replace the placeholder Phonics Check page with a complete diagnostic flow and show readiness on progress/dashboard.
- [x] 6.7 Run backend, frontend, OpenSpec, API, browser, and scope verification from the target directory.

## 7. Professional Multi-round Certification And Localization

- [x] 7.1 Add failing tests for guided versus independent evidence, varied-word transfer, and delayed retention.
- [x] 7.2 Persist certification evidence and expose honest intermediate mastery states.
- [x] 7.3 Add a teacher-led mixed session focused on the earliest unsecured prerequisite.
- [x] 7.4 Localize all learner-facing interface and teacher feedback to Chinese.
- [x] 7.5 Repeat full tests, build, API, and authenticated browser verification.

## 8. Listening And Read-aloud Check

- [x] 8.1 Add failing tests for speech normalization, exact recognition matching, and visible audio/read-aloud controls.
- [x] 8.2 Add reusable browser pronunciation assessment and Chinese error states.
- [x] 8.3 Add reference audio to homepage, rule examples, word analysis, and study words.
- [x] 8.4 Add read-aloud checking to visible decoding words without counting it as phoneme certification.
- [x] 8.5 Repeat tests, build, and browser verification without granting microphone permission automatically.

## 9. Listen Then Repeat Guidance

- [x] 9.1 Add a failing UI test for normal-speed, slow-speed, and read-aloud steps.
- [x] 9.2 Allow the shared audio control to show an explicit Chinese command label.
- [x] 9.3 Present the three-step listen-then-repeat flow in pronunciation practice.
- [x] 9.4 Repeat tests, production build, and authenticated browser verification.

## 10. Complete Sound Mapping And Clear Teacher Voice

- [x] 10.1 Add failing backend tests for `pat`, representative digraph/split-digraph words, complete coverage, segment roles, and IPA notation.
- [x] 10.2 Add failing frontend tests that reject novelty voices, prefer a clear US English voice, wait for voice loading, and show complete sound tiles.
- [x] 10.3 Replace target-only seed segmentation with complete grapheme-to-phoneme mapping and synchronize corrected data into SQLite.
- [x] 10.4 Replace pseudo-phonetic rule values with IPA and expose a structured `sound_map` on study items.
- [x] 10.5 Add deterministic voice ranking and asynchronous browser-voice loading to the shared audio control.
- [x] 10.6 Show Chinese vowel/consonant guidance, complete segment tiles, and the blend result in the study flow.
- [x] 10.7 Run backend/frontend tests, production build, OpenSpec validation, API checks, and authenticated browser verification.

## 11. Chinese Word Meanings

- [x] 11.1 Add failing tests requiring every curated course word to have a Chinese meaning.
- [x] 11.2 Replace English placeholders with reviewed Chinese meanings for all 274 course words.
- [x] 11.3 Display the Chinese meaning in study items without revealing a hidden spelling answer.
- [x] 11.4 Verify `pat` displays `中文释义：轻拍` in the authenticated browser flow.

## 12. Beginner-first Rule Library And Phoneme Audio

- [x] 12.1 Add failing backend/frontend tests for rule sound URLs, audio-file coverage, four simple stages, and `听这个音` controls.
- [x] 12.2 Superseded: remove the inaccurate macOS synthesis path and use reviewed human recordings instead.
- [x] 12.3 Expose rule sound-audio URLs and plain-Chinese memory cues in curriculum responses.
- [x] 12.4 Replace raw-unit browsing with four beginner-facing stages while retaining technical labels as secondary information.
- [x] 12.5 Rebuild rule cards around hear, remember, anchor word, and imitate actions.
- [ ] 12.6 Run full tests, build, asset audit, OpenSpec validation, and authenticated browser playback verification.

## 13. Human-Recorded Core Phoneme Audio

- [x] 13.1 Add failing tests that reject synthesized `.wav` clips for core consonants and vowels.
- [x] 13.2 Add a reviewed mapping from core American-English phonemes to downloadable human teaching recordings.
- [x] 13.3 Bundle the permitted recordings locally and record source, author, and reuse terms.
- [x] 13.4 Return audio only when a rule has a reviewed human recording; never fall back to the unverified synthesized clips.
- [x] 13.5 Make unavailable standalone sounds explicit in Chinese while retaining the clear anchor-word pronunciation.
- [ ] 13.6 Run backend/frontend tests, build, asset audit, API checks, and authenticated browser playback verification.

## 14. Learner Settings And Account Management

- [x] 14.1 Add failing backend tests for safe profile updates and current-password-verified password changes.
- [x] 14.2 Restrict self-service profile fields and add the password-change service/API.
- [x] 14.3 Add failing frontend tests for a visible settings route, editable account form, and pronunciation preferences.
- [x] 14.4 Build the Chinese settings center and connect profile/password operations to the authenticated store.
- [x] 14.5 Persist local pronunciation preferences and apply them to shared word playback.

## 15. PDF-Informed Sound Families

- [x] 15.1 Record the usable structure and reliability limits of `英语--自然拼读-调整(1).pdf`.
- [x] 15.2 Add failing frontend tests for bidirectional spelling-to-sound and sound-to-spelling views.
- [x] 15.3 Generate sound families from reviewed curriculum rules and Chinese example meanings.
- [x] 15.4 Add the sound-family view to the rule library without copying unverified PDF transcriptions.
- [x] 15.5 Run backend/frontend tests, production build, OpenSpec validation, and authenticated browser verification.

## 16. Recoverable Teacher Loop

- [x] 16.1 Add failing backend tests for persisted session recovery, owner isolation, completion state, and pronunciation evidence.
- [x] 16.2 Persist phonics sessions in SQLite and add authenticated current-session/resume APIs.
- [x] 16.3 Add a bounded daily-goal dashboard parameter and pronunciation-attempt API without affecting mastery certification.
- [x] 16.4 Add failing frontend tests for automatic session recovery, daily-target integration, and pronunciation evidence submission.
- [x] 16.5 Connect the teacher UI, preferences, dashboard, and microphone component to the recoverable evidence loop.
- [ ] 16.6 Run backend/frontend tests, production build, OpenSpec validation, API checks, and desktop/mobile browser verification.

## 17. Beginner-Friendly Decoding Choices

- [x] 17.1 Add failing backend tests for three deterministic sound choices, plausible distractors, alternate anchor words, and answer checking.
- [x] 17.2 Generate decoding choices in the teacher service with reviewed sound-audio metadata and anchor-word fallback.
- [x] 17.3 Add failing frontend tests for button-based decoding, playable choices, and unchanged typed spelling practice.
- [x] 17.4 Replace decoding IPA text entry with accessible sound-choice controls and preserve teacher feedback.
- [x] 17.5 Run full backend/frontend tests, production build, OpenSpec validation, and source-level accessibility checks.

## 18. Engineering Health

- [x] 18.1 Reproduce and remove project-owned SQLAlchemy and Pydantic deprecation warnings.
- [x] 18.2 Replace deprecated ORM response conversion calls and verify backend behavior.
- [x] 18.3 Add a failing frontend contract test that rejects full Element Plus and global icon registration.
- [x] 18.4 Register only the used Element Plus components and verify production bundle reduction.
- [x] 18.5 Run full tests, build, OpenSpec validation, warning audit, and diff review.

## 19. Non-Stalling Teacher Progression

- [x] 19.1 Add failing service tests proving same-day retention waits do not block the next rule and due cross-day reviews regain priority.
- [x] 19.2 Expose retention timing in skill evidence without changing certification requirements.
- [x] 19.3 Select the next teachable rule by retention due state, current certification stage, and weakest direction.
- [x] 19.4 Add teacher-plan messaging for new practice, transfer practice, due retention, and waiting states.
- [x] 19.5 Run full backend/frontend tests, build, OpenSpec validation, and diff review.

## 20. Authentication Consistency And Administrator Console

- [x] 20.1 Add failing frontend tests for authenticated-root routing and administrator-only navigation.
- [x] 20.2 Add failing backend tests for administrator listing, account activation, role changes, password reset, self-protection, and inactive login rejection.
- [x] 20.3 Implement protected administrator APIs and authentication enforcement.
- [x] 20.4 Build the Chinese administrator console and connect all account-management actions.
- [ ] 20.5 Verify full tests, production build, OpenSpec, backend health, rule-library API, and authenticated browser behavior.

## 21. Audible Pronunciation And Evidence-Based Progression

- [x] 21.1 Audit all distinct curriculum pronunciation labels and document reviewed, sequential, whole-word, and anchor-word playback behavior.
- [x] 21.2 Research and document a cumulative systematic-synthetic-phonics teaching progression.
- [x] 21.3 Add failing backend tests and truthful audio metadata for atomic sounds, sound sequences, and tricky words.
- [x] 21.4 Add failing frontend tests and make every visible pronunciation label adjacent to a playback action.
- [x] 21.5 Replace the coarse four-stage reference grouping with six cumulative teaching phases without resetting learner evidence.
- [ ] 21.6 Pass the complete pre-PWA test, build, asset, OpenSpec, database, and desktop/mobile browser gate.

## 22. Installable PWA

- [ ] 22.1 Start only after milestone 21.6 passes; specify manifest, service worker, cache boundaries, upgrade behavior, and offline limitations.
- [ ] 22.2 Add failing PWA manifest and service-worker tests.
- [ ] 22.3 Implement installability and offline shell/audio caching without claiming the FastAPI-backed tutor is fully offline.
- [ ] 22.4 Verify installability, update behavior, online/offline recovery, microphone permissions, and desktop/mobile layouts.

## 23. Docker-First Server Deployment

- [x] 23.1 Perform a read-only inventory of server listeners, containers, reverse proxies, domains, Docker networks, storage, and Tailscale state.
- [x] 23.2 Specify a non-conflicting Docker/Compose topology, persistent data volume, secrets, health check, backup, restore, and rollback procedure.
- [x] 23.3 Add and locally verify a production multi-stage image and Compose configuration without binding host ports 80/443.
- [x] 23.4 Present the exact server and Tailscale changes with impact boundaries and obtain current authorization.
- [ ] 23.5 Deploy without interrupting existing Web services; verify health, persistence, authentication, audio, microphone permissions, PWA update behavior, and domain access from a Tailscale client.

## 24. Foundation Sound Introduction

- [x] 24.1 Diagnose the first-sound word-assessment contradiction and specify a non-certifying starter cohort.
- [x] 24.2 Add failing backend tests and persist per-user introduction status separately from mastery evidence.
- [x] 24.3 Add authenticated foundation status/completion APIs with count and starter-rule validation.
- [x] 24.4 Add failing frontend tests and gate normal study behind one-sound-at-a-time Chinese guided introduction.
- [ ] 24.5 Run full automated verification and desktop/mobile browser playback, reload, and transition checks.

## 25. Runtime Security And Data Recovery

- [x] 25.1 Add failing tests for production secret enforcement and stable owner-only local secret generation.
- [x] 25.2 Remove the hard-coded JWT secret and ignore generated local secret files.
- [x] 25.3 Add failing tests and an online SQLite backup command with integrity verification.
- [x] 25.4 Add a guarded restore rehearsal against a disposable database and document Docker volume paths.
- [x] 25.5 Run full security, backup, test, build, OpenSpec, and secret-leak checks.

## 26. Retire Legacy Hanzi API Surface

- [x] 26.1 Add failing regression tests for public legacy Hanzi routes and unused frontend API clients.
- [x] 26.2 Register only authentication, learner settings, administration, and phonics routers.
- [x] 26.3 Remove destructive legacy administrator routes and unused Hanzi/test clients.
- [x] 26.4 Pass focused backend, frontend, and type-check verification.

## 27. Legacy Code Cleanup And Documentation Update

- [x] 27.1 Rename `Characters.vue` → `Rules.vue`, `CharacterTest.vue` → `Diagnostic.vue` with backward-compatible redirects.
- [x] 27.2 Update router and navigation to use new route paths (`/rules`, `/diagnostic`).
- [x] 27.3 Clean up `auth.ts`: remove debug logging, unused `newUser` variable, vestigial `current_level` field.
- [x] 27.4 Move legacy backend routes (`characters.py`, `learning.py`, `progress.py`, `study_session.py`, `test.py`) to `_legacy/`.
- [x] 27.5 Move legacy backend models (`character.py`, `game_record.py`, `learning_record.py`, `sentence.py`, `recycle_bin.py`) to `_legacy/`.
- [x] 27.6 Move legacy fix scripts to `_legacy_scripts/`.
- [x] 27.7 Update `PROJECT_SUMMARY.md` to reflect current phonics app state.

## 28. PDF-Synthesized Semantic Word Segmentation

- [x] 28.1 Analyze every local phonics PDF, record its strengths and reliability limits, and synthesize a source-aware teaching model.
- [x] 28.2 Complete three explicit design-review rounds covering pedagogy, architecture/rollback, and accessibility/verification.
- [x] 28.3 Prefer reviewed whole-word segment maps for all curriculum words and label unseen-word output as heuristic.
- [x] 28.4 Add semantic segment roles and exact character positions to analyzer results without a schema migration.
- [x] 28.5 Render whole words by sound role in study and lookup flows, including accessible line styles, Chinese legends, and numbered split digraphs.
- [x] 28.6 Correct the `wanted` seed spelling-map typo and audit all 274 unique course words for complete curated coverage.
- [x] 28.7 Add backend and frontend regressions for simple vowels/consonants, teams, split digraphs, tricky words, heuristic confidence, and hidden encoding answers.
- [x] 28.8 Pass server image build, runtime API smoke tests, and authenticated desktop/mobile visual verification before marking rollout complete.
