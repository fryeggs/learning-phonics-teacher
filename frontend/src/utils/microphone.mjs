export const microphoneReadiness = ({
  secureContext,
  hasMediaDevices,
  hasSpeechRecognition,
  hasMediaRecorder,
}) => {
  if (!secureContext) {
    return {
      canCapture: false,
      canAssess: false,
      canReplay: false,
      reason: 'insecure-context',
    }
  }
  if (!hasMediaDevices) {
    return {
      canCapture: false,
      canAssess: false,
      canReplay: false,
      reason: 'capture-unsupported',
    }
  }
  return {
    canCapture: true,
    canAssess: Boolean(hasSpeechRecognition),
    canReplay: Boolean(hasMediaRecorder),
    reason: hasSpeechRecognition ? 'ready' : 'recording-only',
  }
}

export const microphoneErrorMessage = (code) => ({
  'permission-timeout': '等待麦克风权限超时。请在地址栏旁选择“允许”，再重新开麦。',
  'not-allowed': '麦克风权限未开启。请在地址栏旁允许使用麦克风后重试。',
  NotAllowedError: '麦克风权限未开启。请在地址栏旁允许使用麦克风后重试。',
  'service-not-allowed': '浏览器禁止了语音识别服务，请检查网站麦克风权限。',
  'audio-capture': '没有找到可用麦克风，请检查设备连接。',
  NotFoundError: '没有找到可用麦克风，请检查设备连接。',
  NotReadableError: '麦克风正被其他程序占用，请关闭占用程序后重试。',
  SecurityError: '浏览器安全设置阻止了麦克风，请改用 HTTPS 学习入口。',
  'no-speech': '没有听到清晰语音，请靠近麦克风再读一次。',
  network: '语音识别服务暂时不可用；录音仍可回放，请稍后再试自动检测。',
  aborted: '本次跟读已停止，请重新开始。',
}[code] || '麦克风或语音识别启动失败，请重新尝试。')

export const captureDurationMs = (target, hasSpeechRecognition) => {
  const wordCount = Math.max(1, String(target || '').trim().split(/\s+/).filter(Boolean).length)
  if (hasSpeechRecognition) {
    return Math.min(20000, wordCount === 1 ? 8000 : Math.max(10000, wordCount * 1800 + 4000))
  }
  return Math.min(20000, wordCount === 1 ? 4500 : Math.max(6500, wordCount * 1800 + 2500))
}

export const requestMicrophone = (getUserMedia, constraints, timeoutMs = 12000) => new Promise((resolve, reject) => {
  let settled = false
  const timer = setTimeout(() => {
    settled = true
    const error = new Error('Microphone permission request timed out')
    error.code = 'permission-timeout'
    reject(error)
  }, timeoutMs)

  Promise.resolve()
    .then(() => getUserMedia(constraints))
    .then((stream) => {
      if (settled) {
        stream?.getTracks?.().forEach((track) => track.stop())
        return
      }
      settled = true
      clearTimeout(timer)
      resolve(stream)
    })
    .catch((error) => {
      if (settled) return
      settled = true
      clearTimeout(timer)
      reject(error)
    })
})
