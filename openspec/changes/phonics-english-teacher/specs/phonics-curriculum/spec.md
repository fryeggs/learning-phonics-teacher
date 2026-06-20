## ADDED Requirements

### Requirement: Structured phonics units
The system SHALL provide a structured phonics curriculum organized into ordered units and lessons based on the referenced natural phonics PDFs.

#### Scenario: List ordered units
- **WHEN** the frontend requests the phonics curriculum
- **THEN** the API returns ordered units covering consonants, short vowels, long vowels, split digraphs, vowel teams, and R-controlled vowels

#### Scenario: Unit includes lesson metadata
- **WHEN** a unit is returned
- **THEN** each lesson includes a stable id, title, level, grapheme, phoneme, rule summary, examples, and practice mode metadata

### Requirement: Rule-to-word examples
The system SHALL associate each phonics rule with decodable example words that demonstrate the target grapheme and sound.

#### Scenario: Rule details include examples
- **WHEN** the learner opens a phonics rule
- **THEN** the response includes example words with spelling, meaning, phoneme segmentation, decoding steps, and spelling hints

#### Scenario: Examples stay code-level appropriate
- **WHEN** the learner studies an early short-vowel rule
- **THEN** the examples emphasize simple decodable words before advanced or exception words

### Requirement: Idempotent seed data
The system SHALL seed the phonics curriculum and word bank idempotently without deleting existing user or Hanzi data.

#### Scenario: Seed runs twice
- **WHEN** the phonics seed routine runs twice
- **THEN** phonics rules and words are not duplicated

#### Scenario: Existing Hanzi tables remain
- **WHEN** phonics tables are created and seeded
- **THEN** existing Hanzi tables remain available in the database

### Requirement: Searchable rule library
The system SHALL provide a searchable phonics rule library by unit, grapheme, phoneme, keyword, and example word.

#### Scenario: Search by grapheme
- **WHEN** the learner searches for `igh`
- **THEN** the system returns the long-i rule for `igh` with examples such as `night` or `light`

#### Scenario: Search by word
- **WHEN** the learner searches for `cake`
- **THEN** the system returns the split-digraph `a_e` rule and the word's decoding guidance

### Requirement: Teacher word analyzer
The system SHALL analyze learner-entered English words against the known phonics rule set and return teacher-readable decoding and spelling guidance.

The analyzer SHALL distinguish deterministic matches from graphemes with multiple common sounds, report rule coverage, and explicitly label high-frequency tricky words rather than pretending every English word is fully regular.

#### Scenario: Analyze known grapheme inside a word
- **WHEN** the learner analyzes `bright`
- **THEN** the system identifies `igh` as a matched grapheme and returns reading steps, spelling steps, and any unknown parts

#### Scenario: Analyze split digraph spelling
- **WHEN** the learner analyzes a word such as `cake`
- **THEN** the system identifies the split digraph rule and explains that the vowel and final `e` work together as one code

#### Scenario: Ambiguous vowel spelling
- **WHEN** the learner analyzes a word containing a grapheme with multiple common pronunciations
- **THEN** the response lists the plausible taught sounds and tells the learner to confirm the word pronunciation

#### Scenario: Tricky high-frequency word
- **WHEN** the learner analyzes a curated irregular word such as `said`
- **THEN** the response labels the irregular part and provides a memory-oriented reading and spelling note

### Requirement: Extended code coverage
The curriculum SHALL extend the local PDF progression with common consonant digraphs, alternate vowel teams, silent-letter patterns, common endings, and tricky high-frequency words.

#### Scenario: List extended units
- **WHEN** the learner requests the complete curriculum
- **THEN** units after the PDF sequence include consonant patterns, alternate vowels, silent letters, endings, and tricky words

### Requirement: Complete grapheme-to-phoneme mapping
The system SHALL represent every taught word as an ordered, complete sound map using IPA and SHALL classify each grapheme as a vowel, consonant, team, silent code, irregular code, or unresolved code.

#### Scenario: Segment a simple CVC word
- **WHEN** the learner studies `pat`
- **THEN** the system returns `p -> /p/`, `a -> /æ/`, and `t -> /t/` in order and instructs the learner to blend the three sounds into `pat`

#### Scenario: Segment a multi-letter grapheme
- **WHEN** the learner studies a word containing `sh`, `igh`, or a split digraph such as `a_e`
- **THEN** the relevant letters are shown as one spelling code for one phoneme rather than as unrelated single-letter sounds

#### Scenario: Explain letters versus sounds
- **WHEN** the learner opens foundational guidance
- **THEN** the system explains in Chinese that English has five primary vowel letters, `y` can act as a vowel, and the alphabetic code represents roughly 44 speech sounds

### Requirement: Beginner-first sound teaching
The system SHALL provide a playable sound recording for every active phonics rule and SHALL present the rule library as four beginner-facing learning stages rather than exposing raw curriculum unit names as the primary navigation.

#### Scenario: Hear a rule sound
- **WHEN** the learner opens any rule card
- **THEN** the card provides a labeled `听这个音` control that plays the taught phoneme or sound sequence itself, independently of the example-word controls

#### Scenario: Learn through one repeated card pattern
- **WHEN** the learner scans the rule library
- **THEN** every card presents the sound, a plain-Chinese memory cue, one anchor word with Chinese meaning, and an instruction to imitate three times

#### Scenario: Follow the simplified route
- **WHEN** the learner opens the rule library without a search query
- **THEN** the primary route contains exactly four stages: single-letter sounds, common letter teams, vowel changes, and special/irregular patterns
