import type { PronunciationAssessment } from '@/utils/pronunciation.mjs'

export interface FoundationLessonCompletion {
  ruleId: number
  repetitions: number
  blendCompleted: boolean
}

export interface StudyAnswerSubmission {
  answer: string
  elapsedSeconds: number
  usedHint: boolean
}

export interface StudyPronunciationEvent {
  word: string
  result: PronunciationAssessment
}
