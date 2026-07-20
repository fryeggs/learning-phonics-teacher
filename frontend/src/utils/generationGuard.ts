export const createGenerationGuard = () => {
  let generation = 0

  const capture = () => generation
  const advance = () => {
    generation += 1
    return generation
  }
  const isCurrent = (request: number) => request === generation

  return { capture, advance, isCurrent }
}
