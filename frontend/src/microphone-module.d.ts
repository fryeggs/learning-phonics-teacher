declare module '@/utils/microphone.mjs' {
  export interface MicrophoneReadiness {
    canCapture: boolean
    canAssess: boolean
    canReplay: boolean
    reason: 'insecure-context' | 'capture-unsupported' | 'recording-only' | 'ready'
  }

  export function microphoneReadiness(input: {
    secureContext: boolean
    hasMediaDevices: boolean
    hasSpeechRecognition: boolean
    hasMediaRecorder: boolean
  }): MicrophoneReadiness

  export function microphoneErrorMessage(code: string): string
  export function captureDurationMs(target: string, hasSpeechRecognition: boolean): number
  export function requestMicrophone(
    getUserMedia: (constraints: MediaStreamConstraints) => Promise<MediaStream>,
    constraints: MediaStreamConstraints,
    timeoutMs?: number,
  ): Promise<MediaStream>
}
