# Phonics English Teacher Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Convert the existing Hanzi learning app into an English phonics teacher that teaches decoding and spelling through structured natural phonics rules.

**Architecture:** Add a new phonics domain beside the legacy Hanzi domain, then route the main frontend experience through the phonics API. The backend owns curriculum data, answer checking, teacher feedback, and progress persistence; the frontend renders the teacher-guided learning loop.

**Tech Stack:** FastAPI, SQLAlchemy, SQLite, Pydantic, pytest, Vue 3, TypeScript, Pinia, Element Plus, Vite.

---

## File Structure

- Create `backend/app/models/phonics.py`: SQLAlchemy models for rules, words, and progress.
- Create `backend/app/schemas/phonics.py`: Pydantic contracts for curriculum, sessions, answers, progress, and dashboard.
- Create `backend/app/data/phonics_seed.py`: curated phonics rule and word seed data based on the PDFs.
- Create `backend/app/services/phonics_service.py`: curriculum, search, session selection, answer checking, feedback, progress.
- Create `backend/app/routes/phonics.py`: `/api/phonics/*` endpoints.
- Modify `backend/app/models/__init__.py`, `backend/app/main.py`: register models and routes.
- Create `backend/tests/test_phonics_service.py`, `backend/tests/test_phonics_api.py`: behavior tests.
- Modify `frontend/src/services/api.ts`: phonics API methods and types.
- Modify `frontend/src/stores/learning.ts`: phonics session/progress store.
- Modify `frontend/src/components/AppLayout.vue`: English phonics navigation and product labels.
- Replace or heavily modify `frontend/src/views/Home.vue`, `Dashboard.vue`, `Study.vue`, `Characters.vue`, `Progress.vue`: phonics-first UX.
- Modify `frontend/src/router/index.ts`: rename visible route semantics while preserving simple paths.
- Modify `frontend/src/components/AudioPlayer.vue`: fix TypeScript issues and support English speech synthesis.
- Modify `README.md`, `start_dev.sh`: update app identity and run instructions.

## Task 1: Backend Tests First

**Files:**
- Create: `backend/tests/test_phonics_service.py`
- Create: `backend/tests/test_phonics_api.py`

- [ ] **Step 1: Write failing service tests**

Create tests that expect:

```python
def test_seed_contains_pdf_course_sequence(db_session):
    service = PhonicsService(db_session)
    service.ensure_seed_data()
    units = service.get_curriculum()
    assert [unit["slug"] for unit in units] == [
        "consonants-1",
        "consonants-2",
        "short-vowels",
        "long-vowels-1",
        "split-digraphs",
        "vowel-teams",
        "long-vowels-4",
        "r-controlled-vowels",
    ]

def test_search_finds_grapheme_and_word(db_session):
    service = PhonicsService(db_session)
    service.ensure_seed_data()
    assert service.search("igh")[0]["grapheme"] == "igh"
    assert service.search("cake")[0]["grapheme"] == "a_e"

def test_answer_feedback_explains_spelling(db_session, test_user):
    service = PhonicsService(db_session)
    service.ensure_seed_data()
    session = service.start_session(test_user.id, "adaptive", 1)
    result = service.submit_answer(test_user.id, session["session_id"], "wrong")
    assert result["is_correct"] is False
    assert result["feedback"]["teacher_explanation"]
```

- [ ] **Step 2: Write failing API tests**

Create tests using FastAPI `TestClient` that expect:

```python
def test_phonics_curriculum_endpoint(client, auth_headers):
    response = client.get("/api/phonics/curriculum", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["units"]

def test_phonics_session_answer_flow(client, auth_headers):
    start = client.post("/api/phonics/session/start", json={"session_type": "adaptive", "target_count": 1}, headers=auth_headers)
    assert start.status_code == 200
    session = start.json()
    answer = client.post(f"/api/phonics/session/{session['session_id']}/answer", json={"answer": session["current_item"]["expected_answer"]}, headers=auth_headers)
    assert answer.status_code == 200
    assert answer.json()["session_completed"] is True
```

- [ ] **Step 3: Run tests and verify RED**

Run:

```bash
./venv/bin/python -m pytest backend/tests/test_phonics_service.py backend/tests/test_phonics_api.py -q
```

Expected: FAIL because phonics modules do not exist.

## Task 2: Backend Phonics Domain

**Files:**
- Create: `backend/app/models/phonics.py`
- Create: `backend/app/schemas/phonics.py`
- Create: `backend/app/data/phonics_seed.py`
- Modify: `backend/app/models/__init__.py`

- [ ] **Step 1: Add models**

Implement:

```python
class PhonicsRule(Base):
    __tablename__ = "phonics_rules"
    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(80), unique=True, nullable=False, index=True)
    unit_slug = Column(String(80), nullable=False, index=True)
    unit_title = Column(String(120), nullable=False)
    lesson_order = Column(Integer, nullable=False, index=True)
    title = Column(String(160), nullable=False)
    grapheme = Column(String(20), nullable=False, index=True)
    phoneme = Column(String(40), nullable=False)
    rule_type = Column(String(40), nullable=False, index=True)
    rule_summary = Column(Text, nullable=False)
    teacher_tip = Column(Text, nullable=False)
    common_mistake = Column(Text, nullable=False)
    level = Column(Integer, default=1, index=True)

class PhonicsWord(Base):
    __tablename__ = "phonics_words"
    id = Column(Integer, primary_key=True, index=True)
    rule_id = Column(Integer, ForeignKey("phonics_rules.id"), nullable=False, index=True)
    word = Column(String(80), nullable=False, index=True)
    meaning = Column(String(200), nullable=False)
    phoneme_segments = Column(Text, nullable=False)
    grapheme_segments = Column(Text, nullable=False)
    decoding_steps = Column(Text, nullable=False)
    spelling_hint = Column(Text, nullable=False)
    difficulty = Column(Integer, default=1, index=True)

class PhonicsProgress(Base):
    __tablename__ = "phonics_progress"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    rule_id = Column(Integer, ForeignKey("phonics_rules.id"), nullable=False, index=True)
    word_id = Column(Integer, ForeignKey("phonics_words.id"), nullable=True, index=True)
    correct_count = Column(Integer, default=0)
    total_attempts = Column(Integer, default=0)
    error_count = Column(Integer, default=0)
    mastery_level = Column(String(20), default="new", index=True)
    next_review = Column(DateTime(timezone=True))
    last_studied = Column(DateTime(timezone=True))
    needs_practice = Column(Boolean, default=False, index=True)
```

- [ ] **Step 2: Add seed data**

Create at least 34 rules covering:

`p b t d c/k g f v s z h m n l r j y w qu a e i o u y a_e e_e i_e o_e u_e ai ay ea ee ey ie igh oa ow ew ui ue ar er ir or ur`

Each rule has 3-5 example words with meanings and decoding steps.

- [ ] **Step 3: Run model import smoke test**

Run:

```bash
./venv/bin/python - <<'PY'
from app.models.phonics import PhonicsRule, PhonicsWord, PhonicsProgress
print(PhonicsRule.__tablename__, PhonicsWord.__tablename__, PhonicsProgress.__tablename__)
PY
```

Expected: prints table names.

## Task 3: Backend Service And Routes

**Files:**
- Create: `backend/app/services/phonics_service.py`
- Create: `backend/app/routes/phonics.py`
- Modify: `backend/app/main.py`

- [ ] **Step 1: Implement service**

Implement methods:

```python
ensure_seed_data()
get_curriculum()
search(query)
start_session(user_id, session_type, target_count)
submit_answer(user_id, session_id, answer)
get_dashboard(user_id)
get_progress(user_id)
```

Use idempotent seed writes and in-memory active sessions for MVP.

- [ ] **Step 2: Implement teacher feedback**

Feedback categories:

```python
correct
spelling_mismatch
short_long_vowel_confusion
wrong_grapheme
needs_review
```

Each response includes `teacher_explanation`, `next_step`, and `focused_review`.

- [ ] **Step 3: Implement routes**

Endpoints:

```text
GET  /api/phonics/curriculum
GET  /api/phonics/rules
GET  /api/phonics/search?q=
GET  /api/phonics/dashboard
GET  /api/phonics/progress
POST /api/phonics/session/start
POST /api/phonics/session/{session_id}/answer
```

- [ ] **Step 4: Run backend phonics tests**

Run:

```bash
./venv/bin/python -m pytest backend/tests/test_phonics_service.py backend/tests/test_phonics_api.py -q
```

Expected: PASS.

## Task 4: Frontend API And Store

**Files:**
- Modify: `frontend/src/services/api.ts`
- Modify: `frontend/src/stores/learning.ts`

- [ ] **Step 1: Add phonics API contracts**

Add methods:

```typescript
phonicsAPI.getCurriculum()
phonicsAPI.search(query)
phonicsAPI.getDashboard()
phonicsAPI.getProgress()
phonicsAPI.startSession({ session_type, target_count })
phonicsAPI.submitAnswer(sessionId, { answer, response_time })
```

- [ ] **Step 2: Update learning store**

Store fields:

```typescript
curriculum
dashboard
progress
currentSession
currentItem
lastFeedback
isLoading
error
```

Actions:

```typescript
loadCurriculum
loadDashboard
loadProgress
startStudySession
submitAnswer
endSession
searchRules
```

- [ ] **Step 3: Run type check**

Run:

```bash
npm --prefix frontend run build
```

Expected initially may fail until view refactor is complete.

## Task 5: Frontend Views

**Files:**
- Modify: `frontend/src/components/AppLayout.vue`
- Modify: `frontend/src/views/Home.vue`
- Modify: `frontend/src/views/Dashboard.vue`
- Modify: `frontend/src/views/Study.vue`
- Modify: `frontend/src/views/Characters.vue`
- Modify: `frontend/src/views/Progress.vue`
- Modify: `frontend/src/router/index.ts`
- Modify: `frontend/src/components/AudioPlayer.vue`

- [ ] **Step 1: Update product language**

Visible product identity becomes `Phonics English Teacher`.

- [ ] **Step 2: Build study UI**

The study page shows:

```text
current word
target grapheme and phoneme
rule summary
sound boxes / grapheme segments
answer input
teacher feedback
next recommendation
```

- [ ] **Step 3: Build rule library**

Reuse `/characters` path if needed but visible label becomes `Phonics Rules`. It supports search and displays units/rules/words.

- [ ] **Step 4: Build dashboard/progress**

Dashboard and progress show phonics totals, due review, current unit, weak areas, and recent accuracy.

- [ ] **Step 5: Fix TypeScript build blockers**

Remove invalid `Heart` import, avoid `process` in browser code, remove `NodeJS` namespace usage, import `ElMessage` where needed, and simplify stale achievement typing if the pages remain.

- [ ] **Step 6: Run frontend build**

Run:

```bash
npm --prefix frontend run build
```

Expected: PASS.

## Task 6: Docs And Runtime Verification

**Files:**
- Modify: `README.md`
- Modify: `start_dev.sh`
- Modify: OpenSpec task checkboxes after implementation.

- [ ] **Step 1: Update docs**

README explains the English phonics teacher, local backend/frontend commands, and core learning loop.

- [ ] **Step 2: Run API verification**

Start backend:

```bash
cd backend && ../venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Verify:

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/api/phonics/curriculum
```

- [ ] **Step 3: Run browser verification**

Start frontend:

```bash
npm --prefix frontend run dev -- --host 127.0.0.1 --port 5173
```

Open `http://127.0.0.1:5173` and verify the phonics learning UI is visible and usable.

- [ ] **Step 4: Final diff review**

Run:

```bash
git status --short
git diff --stat
git diff --check
```

Expected: scoped phonics conversion changes and no whitespace errors.
