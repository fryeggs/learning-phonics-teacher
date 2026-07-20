import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { phonicsAPI } from '@/services/api'
import { createAsyncActionRunner } from '@/utils/asyncAction'
import { createStudySessionState } from '@/stores/studySessionState'
import { mergeMonotonicProjection } from '@/utils/monotonicProjection'
import type {
  DashboardData,
  FoundationStatus,
  LearningPathData,
  PhonicsRule,
  PhonicsUnit,
  ProgressData,
  PronunciationSummary,
  WordAnalysis,
} from '@/types/phonics'

export type {
  CompletionSummary,
  FoundationSoundItem,
  FoundationStatus,
  PhonicsRule,
  PhonicsUnit,
  PhonicsWord,
  StudyItem,
  TeacherFeedback,
  WordAnalysis,
  WordAnalysisMatch,
} from '@/types/phonics'

const pronunciationVersion = (summary: PronunciationSummary) => summary.total_attempts
const foundationVersion = (status: FoundationStatus) => status.completed_count

export const useLearningStore = defineStore('learning', () => {
  const curriculum = ref<PhonicsUnit[]>([])
  const dashboard = ref<DashboardData | null>(null)
  const progress = ref<ProgressData | null>(null)
  const learningPath = ref<LearningPathData | null>(null)
  const searchResults = ref<PhonicsRule[]>([])
  const wordAnalysis = ref<WordAnalysis | null>(null)
  const pronunciationSummary = ref<PronunciationSummary | null>(null)
  const foundationStatus = ref<FoundationStatus | null>(null)
  const isLoading = ref(false)
  const error = ref<string | null>(null)
  let searchRequestSequence = 0
  let analysisRequestSequence = 0
  const studySession = createStudySessionState()
  const {
    currentSession,
    currentItem,
    pendingNextItem,
    pendingCompletionSummary,
    lastFeedback,
    completionSummary,
    hasActiveSession,
    sessionProgress,
  } = studySession

  const totalRules = computed(() => curriculum.value.reduce((sum, unit) => sum + unit.rules.length, 0))

  const run = createAsyncActionRunner(isLoading, error)

  const loadCurriculum = async () => run(async () => {
    const response = await phonicsAPI.getCurriculum()
    curriculum.value = response.data.units
    return curriculum.value
  }, '加载自然拼读课程失败')

  const loadDashboard = async (dailyGoal = 10) => run(async () => {
    const response = await phonicsAPI.getDashboard(dailyGoal)
    dashboard.value = response.data
    pronunciationSummary.value = mergeMonotonicProjection(
      pronunciationSummary.value,
      response.data.pronunciation,
      pronunciationVersion,
    )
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
    foundationStatus.value = mergeMonotonicProjection(
      foundationStatus.value,
      response.data,
      foundationVersion,
    )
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
    foundationStatus.value = mergeMonotonicProjection(
      foundationStatus.value,
      response.data,
      foundationVersion,
    )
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

  const searchAndAnalyzeWord = async (query: string) => {
    const searchRequest = ++searchRequestSequence
    const analysisRequest = ++analysisRequestSequence
    const result = await run(async () => {
      const [searchResponse, analysisResponse] = await Promise.all([
        phonicsAPI.search(query),
        phonicsAPI.analyze(query),
      ])
      const data = {
        rules: searchResponse.data.results as PhonicsRule[],
        analysis: analysisResponse.data as WordAnalysis,
      }
      if (
        searchRequest === searchRequestSequence
        && analysisRequest === analysisRequestSequence
      ) {
        searchResults.value = data.rules
        wordAnalysis.value = data.analysis
      }
      return data
    }, '查询自然拼读规则失败')

    if (
      !result.success
      && searchRequest === searchRequestSequence
      && analysisRequest === analysisRequestSequence
    ) {
      searchResults.value = []
      wordAnalysis.value = null
    }
    return result
  }

  const startStudySession = async (
    sessionType = 'adaptive',
    targetCount = 10,
    profile: { learner_stage?: 'auto' | 'new' | 'some' | 'confident'; self_report?: string } = {},
  ) => {
    const request = studySession.beginReplacement()
    return run(async () => {
      const response = await phonicsAPI.startSession({
        session_type: sessionType,
        target_count: targetCount,
        ...profile,
      })
      studySession.startSession(response.data, request)
      return response.data
    }, '开始自然拼读学习失败')
  }

  const restoreStudySession = async () => {
    const request = studySession.beginReplacement()
    return run(async () => {
      const response = await phonicsAPI.getCurrentSession()
      const session = response.data.session
      studySession.restoreSession(session, request)
      return session
    }, '恢复上次学习失败')
  }

  const recordPronunciationAttempt = async (targetWord: string, transcript: string, isRecognized: boolean) => run(async () => {
    const response = await phonicsAPI.recordPronunciationAttempt({
      target_word: targetWord,
      transcript,
      is_recognized: isRecognized,
    })
    pronunciationSummary.value = mergeMonotonicProjection(
      pronunciationSummary.value,
      response.data,
      pronunciationVersion,
    )
    return response.data
  }, '保存跟读记录失败')

  const submitAnswer = async (answer: string, responseTime = 0, usedHint = false) => {
    const session = currentSession.value
    if (!session) {
      return { success: false, error: '没有正在进行的学习会话' }
    }
    return run(async () => {
      const response = await phonicsAPI.submitAnswer(session.session_id, {
        answer,
        response_time: responseTime,
        used_hint: usedHint
      })
      studySession.applyAnswer(session.session_id, response.data)
      return response.data
    }, '提交答案失败')
  }

  const endSession = () => {
    studySession.endSession()
  }

  const continueSession = () => {
    studySession.continueSession()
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
    searchAndAnalyzeWord,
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
