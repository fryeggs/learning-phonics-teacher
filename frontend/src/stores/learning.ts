import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { getApiErrorMessage, phonicsAPI } from '@/services/api'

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
  sound_map: Array<{
    grapheme: string
    phoneme: string
    sound_hint: string
    role: string
    role_label: string
  }>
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
      sound_map: StudyItem['sound_map']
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
  focused_segment: StudyItem['sound_map'][number] | null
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
    sound_map: StudyItem['sound_map']
    word_chain: {
      from_word: string
      from_grapheme_segments: string[]
      from_phoneme_segments: string[]
      changed_index: number
      before_grapheme: string
      before_phoneme: string
      after_grapheme: string
      after_phoneme: string
    } | null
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

export const useLearningStore = defineStore('learning', () => {
  const curriculum = ref<PhonicsUnit[]>([])
  const dashboard = ref<any>(null)
  const progress = ref<any>(null)
  const learningPath = ref<any>(null)
  const searchResults = ref<PhonicsRule[]>([])
  const wordAnalysis = ref<WordAnalysis | null>(null)
  const currentSession = ref<any>(null)
  const currentItem = ref<StudyItem | null>(null)
  const pendingNextItem = ref<StudyItem | null>(null)
  const pendingCompletionSummary = ref<CompletionSummary | null>(null)
  const lastFeedback = ref<TeacherFeedback | null>(null)
  const completionSummary = ref<CompletionSummary | null>(null)
  const pronunciationSummary = ref<any>(null)
  const foundationStatus = ref<FoundationStatus | null>(null)
  const isLoading = ref(false)
  const error = ref<string | null>(null)
  let activeRequests = 0
  let searchRequestSequence = 0
  let analysisRequestSequence = 0

  const hasActiveSession = computed(() => !!currentSession.value && !!currentItem.value)
  const sessionProgress = computed(() => currentSession.value?.progress || null)
  const totalRules = computed(() => curriculum.value.reduce((sum, unit) => sum + unit.rules.length, 0))

  const run = async <T>(action: () => Promise<T>, fallback: string): Promise<{ success: boolean; data?: T; error?: string }> => {
    try {
      activeRequests += 1
      isLoading.value = true
      error.value = null
      const data = await action()
      return { success: true, data }
    } catch (err: any) {
      error.value = getApiErrorMessage(err, fallback)
      return { success: false, error: error.value || fallback }
    } finally {
      activeRequests = Math.max(0, activeRequests - 1)
      isLoading.value = activeRequests > 0
    }
  }

  const loadCurriculum = async () => run(async () => {
    const response = await phonicsAPI.getCurriculum()
    curriculum.value = response.data.units
    return curriculum.value
  }, '加载自然拼读课程失败')

  const loadDashboard = async (dailyGoal = 10) => run(async () => {
    const response = await phonicsAPI.getDashboard(dailyGoal)
    dashboard.value = response.data
    pronunciationSummary.value = response.data.pronunciation
    return dashboard.value
  }, '加载学习仪表盘失败')

  const loadProgress = async () => run(async () => {
    const response = await phonicsAPI.getProgress()
    progress.value = response.data
    return progress.value
  }, '加载学习进度失败')

  const loadLearningPath = async () => run(async () => {
    const response = await phonicsAPI.getLearningPath()
    learningPath.value = response.data
    return learningPath.value
  }, '加载学习路径失败')

  const loadFoundation = async () => run(async () => {
    const response = await phonicsAPI.getFoundation()
    foundationStatus.value = response.data
    return foundationStatus.value
  }, '加载起步声音课失败')

  const completeFoundationSound = async (
    ruleId: number,
    heardCount: number,
    repetitionCount: number,
    blendCompleted: boolean,
  ) => run(async () => {
    const response = await phonicsAPI.completeFoundationSound(ruleId, {
      heard_count: heardCount,
      repetition_count: repetitionCount,
      blend_completed: blendCompleted,
    })
    foundationStatus.value = response.data
    return foundationStatus.value
  }, '保存起步声音练习失败')

  const searchRules = async (query: string) => {
    const request = ++searchRequestSequence
    return run(async () => {
      const response = await phonicsAPI.search(query)
      if (request === searchRequestSequence) searchResults.value = response.data.results
      return response.data.results as PhonicsRule[]
    }, '搜索自然拼读规则失败')
  }

  const analyzeWord = async (word: string) => {
    const request = ++analysisRequestSequence
    return run(async () => {
      const response = await phonicsAPI.analyze(word)
      if (request === analysisRequestSequence) wordAnalysis.value = response.data
      return response.data as WordAnalysis
    }, '分析英文单词失败')
  }

  const startStudySession = async (
    sessionType = 'adaptive',
    targetCount = 10,
    profile: { learner_stage?: 'auto' | 'new' | 'some' | 'confident'; self_report?: string } = {},
  ) => run(async () => {
    const response = await phonicsAPI.startSession({
      session_type: sessionType,
      target_count: targetCount,
      ...profile,
    })
    currentSession.value = response.data
    currentItem.value = response.data.current_item
    lastFeedback.value = null
    pendingNextItem.value = null
    pendingCompletionSummary.value = null
    completionSummary.value = null
    return response.data
  }, '开始自然拼读学习失败')

  const restoreStudySession = async () => run(async () => {
    const response = await phonicsAPI.getCurrentSession()
    const session = response.data.session
    if (session) {
      currentSession.value = session
      currentItem.value = session.current_item
      lastFeedback.value = null
      pendingNextItem.value = null
      pendingCompletionSummary.value = null
      completionSummary.value = null
    }
    return session
  }, '恢复上次学习失败')

  const recordPronunciationAttempt = async (targetWord: string, transcript: string, isRecognized: boolean) => run(async () => {
    const response = await phonicsAPI.recordPronunciationAttempt({
      target_word: targetWord,
      transcript,
      is_recognized: isRecognized,
    })
    pronunciationSummary.value = response.data
    return response.data
  }, '保存跟读记录失败')

  const submitAnswer = async (answer: string, responseTime = 0, usedHint = false) => {
    if (!currentSession.value) {
      return { success: false, error: '没有正在进行的学习会话' }
    }
    return run(async () => {
      const response = await phonicsAPI.submitAnswer(currentSession.value.session_id, {
        answer,
        response_time: responseTime,
        used_hint: usedHint
      })
      lastFeedback.value = response.data.feedback
      if (response.data.session_completed) {
        pendingCompletionSummary.value = response.data.summary
      } else {
        currentSession.value = { ...currentSession.value, progress: response.data.progress }
        pendingNextItem.value = response.data.next_item
      }
      return response.data
    }, '提交答案失败')
  }

  const endSession = () => {
    currentSession.value = null
    currentItem.value = null
    lastFeedback.value = null
    pendingNextItem.value = null
    pendingCompletionSummary.value = null
  }

  const continueSession = () => {
    if (pendingNextItem.value) {
      currentItem.value = pendingNextItem.value
      pendingNextItem.value = null
      lastFeedback.value = null
      return
    }
    if (pendingCompletionSummary.value) {
      completionSummary.value = pendingCompletionSummary.value
      pendingCompletionSummary.value = null
      currentSession.value = null
      currentItem.value = null
      lastFeedback.value = null
    }
  }

  const clearError = () => {
    error.value = null
  }

  const clearWordAnalysis = () => {
    analysisRequestSequence += 1
    wordAnalysis.value = null
  }

  const clearSearchState = () => {
    searchRequestSequence += 1
    analysisRequestSequence += 1
    searchResults.value = []
    wordAnalysis.value = null
  }

  return {
    curriculum,
    dashboard,
    progress,
    learningPath,
    searchResults,
    wordAnalysis,
    currentSession,
    currentItem,
    pendingNextItem,
    pendingCompletionSummary,
    lastFeedback,
    completionSummary,
    pronunciationSummary,
    foundationStatus,
    isLoading,
    error,
    hasActiveSession,
    sessionProgress,
    totalRules,
    loadCurriculum,
    loadDashboard,
    loadProgress,
    loadLearningPath,
    loadFoundation,
    completeFoundationSound,
    searchRules,
    analyzeWord,
    startStudySession,
    restoreStudySession,
    recordPronunciationAttempt,
    submitAnswer,
    continueSession,
    endSession,
    clearWordAnalysis,
    clearSearchState,
    clearError
  }
})
