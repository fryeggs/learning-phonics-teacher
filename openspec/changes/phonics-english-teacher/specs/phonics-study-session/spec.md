## ADDED Requirements

### Requirement: Teacher-guided session start
The system SHALL start phonics study sessions that select appropriate rules and words for the learner's current progress and requested mode.

#### Scenario: Adaptive session starts
- **WHEN** an authenticated learner starts an adaptive phonics session with a target count
- **THEN** the API returns a session id, session type, ordered study items, the first prompt, teacher guidance, and progress counters

#### Scenario: Review session prioritizes weak items
- **WHEN** an authenticated learner starts a review session
- **THEN** the API prioritizes due or weak phonics rules and words before new content

Weak or due items SHALL also be selected before unseen items during adaptive practice.

### Requirement: Decoding practice
The system SHALL guide learners to read printed English words by mapping graphemes to sounds and blending them.

#### Scenario: Decode prompt
- **WHEN** the current study item is a decoding task
- **THEN** the learner sees the printed word, target rule, sound boxes, decoding steps, and a prompt to choose or enter the expected pronunciation pattern

#### Scenario: Decode feedback
- **WHEN** the learner submits a decoding answer
- **THEN** the system returns correctness, the expected pronunciation, a teacher explanation, and a targeted correction if the answer is wrong

### Requirement: Encoding practice
The system SHALL guide learners to spell words by segmenting sounds and selecting or typing the matching graphemes.

#### Scenario: Spell prompt
- **WHEN** the current study item is an encoding task
- **THEN** the learner sees or hears a word prompt with meaning and must type the spelling or choose the target grapheme

#### Scenario: Spell feedback
- **WHEN** the learner submits a spelling answer
- **THEN** the system compares it case-insensitively, records the attempt, and explains which sound-to-spelling mapping was correct

The study interface SHALL not display the target spelling before the learner submits an encoding answer; pronunciation audio and an optional grapheme scaffold MAY remain available.

The study interface SHALL display a Chinese meaning for every curated course word. Showing the Chinese meaning SHALL NOT reveal the hidden English spelling during an encoding task.

### Requirement: Teacher feedback categories
The system SHALL classify incorrect answers into actionable teacher feedback categories.

#### Scenario: Vowel confusion feedback
- **WHEN** the learner confuses a short vowel with a long vowel
- **THEN** the system explains the vowel rule difference and recommends a focused review item

#### Scenario: Grapheme choice feedback
- **WHEN** the learner chooses the wrong spelling alternative for a sound
- **THEN** the system explains the correct grapheme for that word and shows a word-bank example

### Requirement: Session completion summary
The system SHALL summarize completed sessions with accuracy, practiced rules, weak areas, and next recommendations.

#### Scenario: Complete target count
- **WHEN** the learner answers the final item in a session
- **THEN** the API returns a completion summary and removes the active in-memory session

### Requirement: Mixed diagnostic assessment
The system SHALL provide a diagnostic session that samples ordered curriculum units and measures decoding and encoding separately.

#### Scenario: Start diagnostic
- **WHEN** an authenticated learner starts a diagnostic session
- **THEN** the session contains representative items from multiple units and includes both decoding and encoding prompt modes

#### Scenario: Answer decoding item
- **WHEN** the learner submits the phoneme for a decoding item
- **THEN** the system compares a normalized phoneme answer, records decoding evidence, and returns mode-specific feedback

### Requirement: Intelligible reference pronunciation
The system SHALL choose a clear English reference voice deterministically and SHALL exclude known novelty or effect voices from automatic selection.

#### Scenario: Browser voices load asynchronously
- **WHEN** the learner requests audio before the browser voice list is populated
- **THEN** the audio control waits for the voice list and then selects the highest-ranked supported English voice

#### Scenario: Novelty voice appears first
- **WHEN** `Albert` or another known effect voice is the first `en-US` voice
- **THEN** the system skips it and chooses a preferred normal US English voice such as Samantha when available

#### Scenario: No suitable voice exists
- **WHEN** no non-effect English voice is available
- **THEN** the interface reports the limitation in Chinese instead of playing an unintelligible effect voice
