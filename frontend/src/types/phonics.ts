export interface PhonicsWord {
  id: number
  word: string
  meaning: string
  phoneme_segments: string[]
  grapheme_segments: string[]
  decoding_steps: string[]
  spelling_hint: string
  difficulty: number
  word_ipa: string
}

export interface PhonicsRule {
  id: number
  slug: string
  unit_slug: string
  unit_title: string
  lesson_order: number
  title: string
  grapheme: string
  phoneme: string
  sound_hint: string
  rule_type: string
  rule_summary: string
  teacher_tip: string
  common_mistake: string
  level: number
  sound_audio_url: string | null
  sound_audio_kind: 'human-recording' | 'anchor-word-only'
  sound_audio_urls: string[]
  sound_playback_kind: 'human-recording' | 'human-sequence' | 'anchor-word' | 'whole-word'
  sound_audio_credit: string | null
  memory_tip: string
  words: PhonicsWord[]
}

export interface PhonicsUnit {
  slug: string
  title: string
  rules: PhonicsRule[]
}

export interface SoundMapItem {
  grapheme: string
  phoneme: string
  sound_hint: string
  role: string
  role_label: string
}

export interface StudyItem {
  rule_id: number
  word_id: number
  word: string
  meaning: string
  grapheme: string
  phoneme: string
  rule_title: string
  rule_summary: string
  teacher_tip: string
  common_mistake: string
  phoneme_segments: string[]
  grapheme_segments: string[]
  decoding_steps: string[]
  sound_map: SoundMapItem[]
  word_ipa: string
  blend_text: string
  spelling_hint: string
  prompt_type: string
  prompt: string
  expected_answer: string
  practice_kind: string
  lesson_stage: string
  is_scaffolded: boolean
  used_hint_required: boolean
  repair_id?: string
  repair_phase?: 'guided' | 'independent_check'
  repair_source_word?: string
  story?: {
    id: string
    title: string
    sentences: string[]
    heart_words: string[]
    teacher_note: string
    word_help: Record<string, {
      word: string
      is_heart_word: boolean
      message: string
      sound_map: SoundMapItem[]
      word_ipa: string | null
      blend_text: string
    }>
  }
  answer_choices?: Array<{
    value: string
    label?: string
    phoneme?: string
    grapheme?: string
    anchor_word?: string
    anchor_meaning?: string
    sound_audio_url?: string | null
    sound_audio_kind?: 'human-recording' | 'anchor-word-only'
    sound_audio_urls?: string[]
    sound_playback_kind?: 'human-recording' | 'human-sequence' | 'anchor-word' | 'whole-word'
  }>
}

export interface TeacherFeedback {
  category: string
  teacher_explanation: string
  next_step: string
  focused_review: string | null
  focused_segment: SoundMapItem | null
}

export interface CompletionSummary {
  total_items: number
  correct_answers: number
  accuracy_rate: number
  independent_items: number
  independent_correct_answers: number
  independent_accuracy_rate: number
  guided_retries: number
  repair_attempted: number
  repair_checks_completed: number
  repaired_errors: number
  unresolved_errors: number
  repair_details: Array<{
    source_words: string[]
    check_word: string | null
    status: 'passed' | 'needs_review'
  }>
  recommendations: string[]
}

export interface WordChain {
  from_word: string
  from_grapheme_segments: string[]
  from_phoneme_segments: string[]
  changed_index: number
  before_grapheme: string
  before_phoneme: string
  after_grapheme: string
  after_phoneme: string
}

export interface FoundationSoundItem {
  rule_id: number
  grapheme: string
  phoneme: string
  sound_hint: string
  sound_audio_urls: string[]
  sound_playback_kind: 'human-recording'
  anchor_word: string
  anchor_meaning: string
  quick_blend: {
    word: string
    meaning: string
    grapheme_segments: string[]
    phoneme_segments: string[]
    word_ipa: string
    sound_map: SoundMapItem[]
    word_chain: WordChain | null
  } | null
  heard_count: number
  repetition_count: number
  completed: boolean
}

export interface FoundationStatus {
  items: FoundationSoundItem[]
  next_item: FoundationSoundItem | null
  completed_count: number
  total_count: number
  is_complete: boolean
}

export interface WordAnalysisMatch {
  rule_id: number
  grapheme: string
  text: string
  phoneme: string
  sound_hint: string
  rule_title: string
  rule_summary: string
  teacher_tip: string
  rule_type: string
  possible_phonemes: string[]
  role: string
  role_label: string
  positions?: number[]
  start: number
  end: number
}

export interface WordAnalysis {
  word: string
  matches: WordAnalysisMatch[]
  unknown_parts: Array<{ text: string; start: number; end: number }>
  coverage_percent: number
  is_tricky: boolean
  confidence: 'high' | 'review' | 'tricky'
  pronunciation_hint: string | null
  approximation_note: string
  word_ipa: string | null
  blend_text: string
  syllable_count_hint: number
  syllable_steps: string[]
  teacher_steps: string[]
  spelling_steps: string[]
  analysis_source: 'curated-course-word' | 'rule-heuristic'
}

export interface SessionProgress {
  current: number
  total: number
  percentage: number
  correct: number
}

export interface StudySession {
  session_id: string
  current_item: StudyItem | null
  progress: SessionProgress
}

export interface PronunciationSummary {
  total_attempts: number
  recognized_attempts: number
  recognition_rate?: number
}

export interface DashboardData {
  today_mission?: {
    title: string
    focus_grapheme: string
    reward: string
    steps: string[]
  }
  daily_plan?: { summary?: string; remaining: number; focus: string }
  foundation?: { is_complete: boolean; completed_count: number; total_count: number }
  weekly_report?: {
    learning_days: number
    can_do: string[]
    needs_help: string
    home_activity: string
    attempts: number
    independent_words: number
    accuracy_rate: number
  }
  pronunciation?: PronunciationSummary
  completed_today: number
  daily_goal: number
  mastered_rules: number
  recommendation: string
  streak_days: number
  learned_rules: number
  total_rules: number
  needs_practice: number
}

export interface LearningPathData {
  teacher_plan: { next_action: string } | null
  units: Array<{
    slug: string
    title: string
    state: string
    secure_rules: number
    total_rules: number
    readiness_percent: number
  }>
}

export type ProgressData = Record<string, unknown>
