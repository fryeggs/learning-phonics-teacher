# Foundation Sound Introduction Design

## Goal

Teach the first productive sound set before asking the learner to decode or spell words. Listening and guided repetition are preparation, not mastery evidence.

## Flow

The starter set is `s a t p i n m d`. The study page checks foundation status before starting a teacher session. If any starter sound is incomplete, it presents exactly one sound:

1. Show the grapheme and IPA.
2. Play the reviewed standalone human recording.
3. Play one anchor word.
4. Ask the learner to imitate three times.
5. Enable `完成这个音` only after the standalone recording has started at least once.

Completing the action persists an introduction record and advances to the next sound. After all eight are introduced, the normal teacher session begins with cumulative word-level decoding and encoding.

## Data And API

`PhonicsIntroductionProgress` stores one row per user and rule with `heard_count`, `repetition_count`, and `completed_at`. It is independent of `PhonicsSkillEvidence`, `PhonicsCertificationEvidence`, and `PhonicsProgress`.

- `GET /api/phonics/foundation` returns ordered starter items, completion status, the next item, and counts.
- `POST /api/phonics/foundation/{rule_id}/complete` requires `heard_count >= 1` and `repetition_count >= 3`, rejects non-starter rules, and is idempotent.

The server remains authoritative. Client-side button state prevents accidental submission but does not replace request validation.

## Error Handling

Missing reviewed standalone audio is a server data-integrity error and prevents that starter item from being returned as completable. Cross-user records are impossible because user identity comes from the authenticated token. Repeated completion updates counts without creating duplicate rows.

## Verification

- Backend tests prove ordering, persistence, idempotency, validation, and strict separation from mastery evidence.
- Frontend tests prove the foundation gate appears before teacher-session start, requires playback, uses Chinese commands, and resumes after reload.
- Full test/build/OpenSpec/database checks pass.
- Browser verification must play the first and final starter sounds and confirm that completing all eight reveals normal study.

