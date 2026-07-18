declare module '@/utils/wordSegments.mjs' {
  export interface WordSegmentInput {
    grapheme: string
    phoneme: string
    role: string
    role_label: string
  }

  export interface AnalysisMatchInput extends WordSegmentInput {
    start: number
    end: number
    positions?: number[]
  }

  export interface UnknownPartInput {
    text: string
    start: number
    end: number
  }

  export interface DisplayWordSegment {
    text: string
    role: string
    roleLabel: string
    phoneme: string
    groupLabel: string
    start: number
    end: number
  }

  export function buildStudyWordSegments(word: string, soundMap?: WordSegmentInput[]): DisplayWordSegment[]
  export function buildAnalysisWordSegments(
    word: string,
    matches?: AnalysisMatchInput[],
    unknownParts?: UnknownPartInput[],
  ): DisplayWordSegment[]
}
