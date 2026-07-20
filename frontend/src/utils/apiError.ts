interface ApiErrorBody {
  detail?: unknown
}

interface ApiErrorResponse {
  data?: ApiErrorBody
}

interface ApiErrorLike {
  response?: ApiErrorResponse
}

const isRecord = (value: unknown): value is Record<string, unknown> =>
  typeof value === 'object' && value !== null

const asApiError = (error: unknown): ApiErrorLike | null =>
  isRecord(error) ? error as ApiErrorLike : null

export const apiErrorMessage = (error: unknown, fallback: string): string => {
  const detail = asApiError(error)?.response?.data?.detail
  return typeof detail === 'string' && detail.trim() ? detail : fallback
}
