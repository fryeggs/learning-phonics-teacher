import { apiErrorMessage } from './apiError.ts'

export interface MutableValue<T> {
  value: T
}

export interface AsyncActionResult<T> {
  success: boolean
  data?: T
  error?: string
}

export interface AsyncActionOptions {
  trackLoading?: boolean
}

export const createAsyncActionRunner = (
  isLoading: MutableValue<boolean>,
  error: MutableValue<string | null>,
) => {
  let activeTrackedRequests = 0
  let latestRequest = 0

  return async <T>(
    action: () => Promise<T>,
    fallback: string,
    { trackLoading = true }: AsyncActionOptions = {},
  ): Promise<AsyncActionResult<T>> => {
    const request = ++latestRequest
    if (trackLoading) {
      activeTrackedRequests += 1
      isLoading.value = true
    }
    error.value = null

    try {
      const data = await action()
      return data === undefined ? { success: true } : { success: true, data }
    } catch (cause: unknown) {
      const message = apiErrorMessage(cause, fallback)
      if (request === latestRequest) error.value = message
      return { success: false, error: message }
    } finally {
      if (trackLoading) {
        activeTrackedRequests = Math.max(0, activeTrackedRequests - 1)
        isLoading.value = activeTrackedRequests > 0
      }
    }
  }
}
