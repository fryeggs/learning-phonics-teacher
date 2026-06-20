declare module '@/utils/soundFamilies.mjs' {
  export interface SoundFamilyExample {
    word: string
    meaning: string
  }

  export interface SoundFamily {
    phoneme: string
    graphemes: string[]
    examples: SoundFamilyExample[]
    soundAudioUrls: string[]
    playbackKind: 'human-recording' | 'human-sequence' | 'anchor-word' | 'whole-word'
    anchorWord: string
  }

  export interface FamilySound {
    phoneme: string
    audioUrls: string[]
    playbackKind: 'human-recording' | 'human-sequence' | 'anchor-word' | 'whole-word'
    anchorWord: string
  }

  export interface SpellingFamily {
    grapheme: string
    phonemes: string[]
    sounds: FamilySound[]
    examples: SoundFamilyExample[]
  }

  export function groupRulesBySound(rules: unknown[]): SoundFamily[]
  export function groupRulesBySpelling(rules: unknown[]): SpellingFamily[]
}
