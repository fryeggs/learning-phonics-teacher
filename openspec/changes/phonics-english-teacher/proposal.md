## Why

The current project is a Hanzi learning system, but the target product is an English phonics teacher that guides the learner to decode and spell English words using systematic phonics rules. The app needs a domain shift from Chinese character recognition to a rule-based English reading and spelling loop grounded in the natural phonics PDFs in the project directory.

## What Changes

- **BREAKING** Replace the primary learning domain from Hanzi characters, pinyin, strokes, radicals, and Hanzi sentences to phonics rules, graphemes, phonemes, example words, decoding steps, and spelling practice.
- Add a structured phonics curriculum based on the referenced PDFs: consonants, short vowels, long vowels, split digraphs, vowel teams, and R-controlled vowels.
- Add teacher-style guidance that explains how to read an English word from print to sound and how to spell it from sound to print.
- Add training modes for decoding, encoding, rule recognition, and review.
- Preserve useful platform behavior: authentication, study sessions, spaced review, progress tracking, responsive web UI, and local development workflow.
- Replace visible Chinese-character product language with English-learning language across the main user journey.
- Provide verification coverage for phonics course data, API behavior, study session progression, and frontend build/runtime access.

## Capabilities

### New Capabilities

- `phonics-curriculum`: Defines phonics units, rules, grapheme-to-sound mappings, example words, decoding steps, spelling notes, and seeded course data.
- `phonics-study-session`: Defines teacher-guided study sessions for decoding, encoding, rule recognition, feedback, and spaced review.
- `phonics-progress`: Defines learner progress, mastery states, review counts, recommendations, and dashboard summaries for phonics learning.

### Modified Capabilities

- None. No existing OpenSpec capabilities are present in this project.

## Impact

- Backend models, schemas, services, routes, seed data, and tests under `backend/app` and `backend/tests`.
- SQLite database initialization and migration behavior for local development.
- Frontend API client, Pinia learning store, router labels, layout, dashboard, study page, rules library, progress page, and tests/build configuration under `frontend/src`.
- Documentation in `README.md`, OpenSpec artifacts under `openspec/changes/phonics-english-teacher`, and implementation plan under `docs/superpowers/plans`.
- No sensitive credentials are read or emitted. Existing unrelated dirty files in the original checkout remain untouched because implementation occurs in an isolated worktree.
