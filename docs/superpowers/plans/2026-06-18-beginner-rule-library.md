# Beginner Rule Library And Phoneme Audio Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Let a beginner hear every taught sound directly and learn all rules through one four-stage, four-action method.

**Architecture:** Keep curriculum data in the backend and static audio in `frontend/public/audio/phonics`. Derive each asset URL from the stable rule slug, generate assets reproducibly with macOS `say` phoneme input, and keep the Vue page responsible only for grouping and presentation.

**Tech Stack:** Python, FastAPI, SQLAlchemy, Vue 3, Element Plus, macOS Speech Synthesis, Node test runner, pytest, OpenSpec.

---

### Task 1: Contract Tests

**Files:**
- Modify: `backend/tests/test_phonics_service.py`
- Modify: `frontend/tests/teacher-ui.test.mjs`

- [ ] Add a backend test that every curriculum rule returns `/audio/phonics/<slug>.aiff`, a Chinese `memory_tip`, and an existing non-empty file.
- [ ] Add a frontend test requiring exactly four route definitions and visible `听这个音`, `一句话记住`, `代表词`, and `跟着读 3 次` labels.
- [ ] Run the focused tests and confirm failure because audio metadata and beginner stages are absent.

### Task 2: Reproducible Sound Assets

**Files:**
- Create: `scripts/generate_phonics_audio.py`
- Create: `frontend/public/audio/phonics/*.wav`
- Modify: `backend/app/data/phonics_seed.py`
- Modify: `backend/app/models/phonics.py`

- [ ] Define an explicit IPA-to-Apple-phoneme mapping for every unique taught sound, including sequences such as `/kw/`, `/eɪ/`, `/ʃən/`, and `/ɪŋ/`.
- [ ] Generate each rule asset with Samantha using phoneme input and short surrounding silence; use full-word synthesis only for whole-word irregular rules.
- [ ] Expose the deterministic asset URL and a rule-type-specific Chinese memory cue from `PhonicsRule.to_dict`.
- [ ] Audit every active rule for a non-empty asset and run the backend test green.

### Task 3: Four-stage Teacher UI

**Files:**
- Modify: `frontend/src/stores/learning.ts`
- Create: `frontend/src/components/PhonemeAudio.vue`
- Modify: `frontend/src/views/Characters.vue`

- [ ] Add `sound_audio_url` and `memory_tip` to the frontend rule type.
- [ ] Implement a dedicated static-audio button that plays and stops one rule sound without invoking speech synthesis.
- [ ] Group existing units into four fixed beginner stages and expose technical unit names only as compact secondary text.
- [ ] Render each card in the same action order: sound playback, memory cue, one translated anchor word, imitate three times.
- [ ] Run frontend tests and production build green.

### Task 4: Runtime Verification

**Files:**
- Modify: `openspec/changes/phonics-english-teacher/tasks.md`

- [ ] Restart only the project development backend so synchronized curriculum metadata is served.
- [ ] Verify all backend tests, all frontend tests, production build, `git diff --check`, and strict OpenSpec validation.
- [ ] Open the authenticated rule library, confirm the four-stage navigation, and play both `/æ/` and `/p/` rule audio.
- [ ] Mark milestone 12 complete only after the audio controls enter playback state and no missing-asset request appears.
