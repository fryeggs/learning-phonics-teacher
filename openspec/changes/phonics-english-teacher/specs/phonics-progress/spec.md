## ADDED Requirements

### Requirement: Persist phonics mastery
The system SHALL persist per-learner mastery for phonics rules and words using spaced-review states.

#### Scenario: Correct answer advances mastery
- **WHEN** the learner answers a phonics item correctly
- **THEN** the system increments correct attempts, advances mastery when appropriate, and schedules the next review later

#### Scenario: Incorrect answer weakens mastery
- **WHEN** the learner answers a phonics item incorrectly
- **THEN** the system records the error, marks the item for practice, and schedules an earlier review

### Requirement: Dashboard summary
The system SHALL provide a phonics dashboard summary that helps the learner understand what to do next.

#### Scenario: Dashboard includes learning status
- **WHEN** the learner opens the dashboard
- **THEN** the UI shows total rules, learned rules, mastered rules, due review count, current unit, recent accuracy, and recommended next action

### Requirement: Progress by curriculum unit
The system SHALL report progress grouped by phonics unit.

#### Scenario: Progress page groups units
- **WHEN** the learner opens progress
- **THEN** each curriculum unit shows counts for new, learning, reviewing, mastered, and needs-practice items

### Requirement: Weak-area recommendations
The system SHALL recommend focused practice based on recent mistakes and due reviews.

#### Scenario: Recommendation after mistakes
- **WHEN** the learner has repeated errors on short vowels
- **THEN** the system recommends short-vowel review before introducing later vowel teams

### Requirement: Daily teacher supervision
The system SHALL track daily answered items and consecutive study days, then return a concrete daily plan showing completed and remaining practice.

#### Scenario: First answer today
- **WHEN** a learner submits the first answer of the day
- **THEN** the dashboard reports one completed item, the remaining daily target, and a one-day streak

### Requirement: Bidirectional mastery evidence
The system SHALL track decoding and encoding evidence independently for every learner and phonics rule.

#### Scenario: One direction only
- **WHEN** a learner has secure decoding evidence but insufficient encoding evidence for a rule
- **THEN** the rule is not reported as fully secure and the teacher plan requests spelling practice

#### Scenario: Both directions secure
- **WHEN** decoding and encoding each meet the configured evidence threshold
- **THEN** the rule is reported as secure in the learning path

### Requirement: Ordered learning path
The system SHALL return unit readiness and unlock state using prerequisite order and bidirectional evidence.

#### Scenario: Find next lesson
- **WHEN** the learner requests the learning path
- **THEN** the response identifies the earliest unsecured rule, explains the missing evidence, and unlocks only the current unit plus completed prior units
