import { computed, ref } from 'vue'
import { createGenerationGuard } from '../utils/generationGuard.ts'
import type {
  CompletionSummary,
  SessionProgress,
  StudyItem,
  StudySession,
  TeacherFeedback,
} from '@/types/phonics'

export type StudyAnswerTransition = {
  session_completed: true
  feedback: TeacherFeedback
  summary: CompletionSummary
} | {
  session_completed: false
  feedback: TeacherFeedback
  next_item: StudyItem
  progress: SessionProgress
}

export const createStudySessionState = () => {
  const currentSession = ref<StudySession | null>(null)
  const currentItem = ref<StudyItem | null>(null)
  const pendingNextItem = ref<StudyItem | null>(null)
  const pendingCompletionSummary = ref<CompletionSummary | null>(null)
  const lastFeedback = ref<TeacherFeedback | null>(null)
  const completionSummary = ref<CompletionSummary | null>(null)
  const replacementGeneration = createGenerationGuard()

  const hasActiveSession = computed(() => !!currentSession.value && !!currentItem.value)
  const sessionProgress = computed(() => currentSession.value?.progress || null)

  const clearTransition = () => {
    lastFeedback.value = null
    pendingNextItem.value = null
    pendingCompletionSummary.value = null
  }

  const setSession = (session: StudySession | null, clearCompletion: boolean) => {
    currentSession.value = session
    currentItem.value = session?.current_item || null
    clearTransition()
    if (clearCompletion) completionSummary.value = null
  }

  const beginReplacement = replacementGeneration.advance

  const startSession = (
    session: StudySession,
    request = replacementGeneration.capture(),
  ) => {
    if (!replacementGeneration.isCurrent(request)) return false
    setSession(session, true)
    return true
  }

  const restoreSession = (
    session: StudySession | null,
    request = replacementGeneration.capture(),
  ) => {
    if (!replacementGeneration.isCurrent(request)) return false
    // A null server response is authoritative for active work, but a completed
    // summary remains available when the learner revisits the page.
    setSession(session, session !== null)
    return true
  }

  const applyAnswer = (sessionId: string, transition: StudyAnswerTransition) => {
    const session = currentSession.value
    if (!session || session.session_id !== sessionId) return false

    clearTransition()
    lastFeedback.value = transition.feedback
    if (transition.session_completed) {
      pendingCompletionSummary.value = transition.summary
    } else {
      currentSession.value = { ...session, progress: transition.progress }
      pendingNextItem.value = transition.next_item
    }
    return true
  }

  const continueSession = () => {
    if (pendingNextItem.value) {
      currentItem.value = pendingNextItem.value
      clearTransition()
      return
    }
    if (pendingCompletionSummary.value) {
      const summary = pendingCompletionSummary.value
      replacementGeneration.advance()
      setSession(null, false)
      completionSummary.value = summary
    }
  }

  const endSession = () => {
    replacementGeneration.advance()
    setSession(null, false)
  }

  return {
    currentSession,
    currentItem,
    pendingNextItem,
    pendingCompletionSummary,
    lastFeedback,
    completionSummary,
    hasActiveSession,
    sessionProgress,
    beginReplacement,
    startSession,
    restoreSession,
    applyAnswer,
    continueSession,
    endSession,
  }
}
