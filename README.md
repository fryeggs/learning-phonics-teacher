# Phonics English Teacher

The rule library supports course order, spelling-to-sound families, and sound-to-spelling families. The two family views adopt the tree-map organization from `英语--自然拼读-调整(1).pdf`, while IPA, audio, and examples continue to come from the project's reviewed structured curriculum rather than copying inconsistent PDF transcriptions.

Phonics English Teacher is a local web app for learning English through natural phonics. It guides the learner to decode printed words into sounds and encode heard or prompted words back into spelling.

The public repository intentionally excludes runtime databases, secrets, learner data, private reference PDFs, and third-party human-recording files. See `THIRD_PARTY_NOTICES.md` and run `python scripts/sync_human_phonics_audio.py` before building when your instructional use complies with the source site's terms.

## What It Teaches

- Consonants: `p b t d c/k g f v s z h m n l r j y w qu`
- Short vowels: `a e i o u y`
- Long vowels and split digraphs: `a_e e_e i_e o_e u_e`
- Vowel teams: `ai ay ea ee ey ie igh oa ow ew ui ue`
- R-controlled vowels: `ar er ir or ur`
- Consonant patterns: `sh ch th wh ph ck ng nk tch dge`, soft `c/g`, and voiced `s/th`
- Alternate vowel spellings: both common sounds of `ea`, `oo`, and `ow`, plus `ou oi oy au aw air ear`
- Silent-letter patterns, common endings, and high-frequency tricky words

The learning loop is teacher-guided:

1. Find the grapheme.
2. Say the phoneme.
3. Blend sounds left to right.
4. Spell from sound back to print.
5. Review weak rules using spaced practice.

Print-to-sound questions use three playable sound choices, so beginners do not need a special IPA keyboard. Choosing to hear a target or option before answering is treated as guided practice rather than independent mastery evidence. Sound-to-print questions still require typing the complete spelling.

The dashboard uses the learner's saved daily practice target, tracks consecutive study days, and puts weak or due words first. The word analyzer reports coverage, alternate possible sounds, a syllable-count hint, and a special heart-word routine for irregular spellings.

Unfinished teacher sessions are stored in SQLite and automatically recovered when the learner returns to the study page. Browser microphone results are stored as intelligibility-practice evidence, but they remain separate from decoding, spelling, retention, and mastery certification.

English is not perfectly phonetic. The app therefore marks ambiguous and tricky words for confirmation instead of claiming that one printed pattern always has one pronunciation.

## Tech Stack

- Backend: FastAPI, SQLAlchemy, SQLite
- Frontend: Vue 3, TypeScript, Pinia, Element Plus, Vite
- Tests: pytest and frontend production build

## Local Development

Install backend and frontend dependencies:

```bash
cd backend
pip install -r requirements.txt

cd ../frontend
npm install
```

Start the complete local application:

```bash
./start_dev.sh
```

The development server exposes both the Vue interface and FastAPI routes through one local origin. This avoids a half-started state where the page opens but the rule library and study APIs are unavailable.

For conventional two-process development, start FastAPI separately and disable the embedded development transport:

```bash
cd backend
../venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8018

cd ../frontend
VITE_EMBED_BACKEND=false npm run dev -- --host 127.0.0.1 --port 5174
```

Open:

- Application: http://127.0.0.1:5174
- Integrated health check: http://127.0.0.1:5174/health

## Main API

- `GET /api/phonics/curriculum`
- `GET /api/phonics/search?q=igh`
- `GET /api/phonics/analyze?word=bright`
- `GET /api/phonics/dashboard`
- `GET /api/phonics/progress`
- `GET /api/phonics/session/current`
- `POST /api/phonics/session/start`
- `POST /api/phonics/session/{session_id}/answer`
- `POST /api/phonics/pronunciation-attempts`
- `DELETE /api/admin/users/{user_id}` (administrator only; permanently removes the account and owned learning data)

## Verification

```bash
./venv/bin/python -m pytest backend/tests/test_phonics_service.py backend/tests/test_phonics_api.py -q
npm --prefix frontend run build
npm --prefix frontend test
```

## Runtime Secrets And Database Backups

Local development creates `backend/app/database/.jwt_secret` with owner-only permissions when `SECRET_KEY` is not set. Production and Docker deployments must provide a secret of at least 32 characters through the runtime environment; the application refuses to start in `ENVIRONMENT=production` without it. Never commit or print this value.

Create and verify an online SQLite backup while the application is running:

```bash
./venv/bin/python backend/scripts/database_backup.py backup \
  --database backend/app/database/hanzi_learning.db \
  --backup-dir backups
```

Restore is intentionally guarded and must run only after the application container/process has stopped:

```bash
./venv/bin/python backend/scripts/database_backup.py restore \
  --backup backups/hanzi_learning-YYYYMMDDTHHMMSSffffffZ.db \
  --database backend/app/database/hanzi_learning.db \
  --backup-dir backups \
  --confirm-application-stopped
```

The restore command verifies the candidate, creates a pre-restore backup, restores through a temporary database, and verifies the result before replacing the target. Docker deployment must mount `backend/app/database` and `backups` as persistent volumes rather than storing them in the image layer.

## Docker Production Deployment

The generic production Compose topology exposes only the frontend on loopback at port `8088` and keeps FastAPI in a private Docker network. The audited server is an explicit exception because its Docker bridge resolves service names but cannot pass container traffic: `docker-compose.server.yml` uses host networking only for the two Learning containers, with FastAPI bound to `127.0.0.1:18089` and Nginx bound to `127.0.0.1:8088`. It does not alter Docker daemon, proxy, Tailscale, DNS, firewall, or unrelated container settings.

On the target server, keep the complete deployment under `/media/qingshan/D/Learning`. Run every Compose and backup command from that directory so the relative persistent paths remain on the requested storage location.

Create the runtime environment without committing the secret:

```bash
cp .env.docker.example .env
umask 077
generated_secret="$(openssl rand -hex 32)"
sed -i.bak "s/^SECRET_KEY=.*/SECRET_KEY=${generated_secret}/" .env
rm -f .env.bak
unset generated_secret
```

Build and start:

```bash
docker compose -f docker-compose.server.yml config
docker compose -f docker-compose.server.yml build
docker compose -f docker-compose.server.yml up -d
docker compose -f docker-compose.server.yml ps
curl -fsS http://127.0.0.1:8088/health
curl -fsS http://127.0.0.1:8088/api/phonics/curriculum
```

Persistent host paths are:

- SQLite and the generated local secret directory: `/media/qingshan/D/Learning/backend/app/database`
- Media: `/media/qingshan/D/Learning/backend/media`
- Verified backups: `/media/qingshan/D/Learning/backups`

Before an upgrade, create a backup from the running backend container:

```bash
docker compose -f docker-compose.server.yml exec backend python scripts/database_backup.py backup \
  --database app/database/hanzi_learning.db \
  --backup-dir backups
```

Rollback means restoring the prior image or source revision and restarting the Compose project. A database restore is a separate guarded operation: stop the application first, run the documented restore command, then start and verify health. Never restore over a running SQLite writer.

The local Mac does not have Docker installed, so local development uses `./start_dev.sh`. The server image build, loopback listeners, container health, API, authentication, audio, and restart persistence are verified on the Docker-capable target server.
