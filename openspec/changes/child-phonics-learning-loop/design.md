# Design

## Invariants

1. One printed position belongs to at most one sound unit.
2. A hinted or scaffolded answer never counts as independent certification.
3. Story comprehension records practice, not phonics mastery.
4. Encoding never reveals the target spelling before submission.
5. Browser speech recognition remains whole-word intelligibility evidence only.

## Session composition

Teacher sessions use about 60% current-target items, 20% due/weak recall, and
20% cumulative transfer. Word tasks alternate decoding and encoding. The final
item is a human-curated micro-story unlocked by the learner's current course
position. It contains word-level help, explicitly marked heart words, and one
meaning question.

Incorrect word answers receive a segment error category and a single scaffolded
retry inserted into the persisted session. That retry is always guided evidence.
Review intervals consider correctness, hints, response time, and accumulated
success while certification continues to use the existing stricter model.

## Frontend

`Study.vue` becomes a compact staged lesson. `SoundBoxBuilder.vue` supplies touch,
click, and drag interactions. `StoryReader.vue` supplies narration, word focus,
sound help, and the comprehension choices. Dashboard statistics remain available
but the primary surface becomes today's mission and a collapsible parent report.

## Rollback

Restore the source snapshot
`backups/source-snapshots/child-learning-upgrade-20260718T000000Z`, rebuild only
the two Learning images, and keep the database. No schema rollback is required.
