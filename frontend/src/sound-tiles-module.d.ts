declare module '@/utils/soundTiles.mjs' {
  export interface SpellingSegment {
    grapheme: string
    expectedIndex: number
  }

  export function scrambleTileIds(ids: string[], seed?: string): string[]
  export function spellingAnswerFromSegments(
    segments: Array<SpellingSegment | null>,
    expectedWord: string,
  ): string
}
