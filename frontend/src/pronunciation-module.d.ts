declare module '@/utils/pronunciation.mjs' {
  export interface PronunciationAssessment {
    target: string
    transcript: string
    alternatives: string[]
    isCorrect: boolean
  }

  export function normalizeSpeech(value: string): string
  export function assessPronunciation(target: string, alternatives: string[]): PronunciationAssessment
}
