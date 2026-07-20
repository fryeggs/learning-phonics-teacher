import { createGenerationGuard } from '../utils/generationGuard.ts'

export interface MutableIdentity<T> {
  value: T | null
}

export const createAuthIdentityState = <T>(identity: MutableIdentity<T>) => {
  const generation = createGenerationGuard()

  const capture = generation.capture
  const isCurrent = generation.isCurrent
  const beginReplacement = generation.advance
  const replace = (request: number, value: T) => {
    if (!isCurrent(request)) return false
    identity.value = value
    return true
  }
  const clear = () => {
    generation.advance()
    identity.value = null
  }

  return {
    capture,
    isCurrent,
    beginReplacement,
    replace,
    clear,
  }
}
