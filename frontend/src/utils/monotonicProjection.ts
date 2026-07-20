export const mergeMonotonicProjection = <T>(
  current: T | null,
  incoming: T,
  versionOf: (value: T) => number,
) => (
  current && versionOf(current) > versionOf(incoming)
    ? current
    : incoming
)
