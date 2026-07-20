declare module '@/utils/tokenExpiry.mjs' {
  export function decodeJwtPayload(token: string): Record<string, unknown> | null
  export function isTokenExpiringSoon(
    token: string,
    nowMs?: number,
    thresholdMs?: number,
  ): boolean
}
