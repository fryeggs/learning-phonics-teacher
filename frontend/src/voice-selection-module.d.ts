declare module '@/utils/voiceSelection.mjs' {
  export function chooseTeachingVoice(voices: SpeechSynthesisVoice[], requestedLanguage?: string): SpeechSynthesisVoice | null
  export function loadTeachingVoice(speechSynthesis: SpeechSynthesis, requestedLanguage?: string, timeoutMs?: number): Promise<SpeechSynthesisVoice | null>
}
