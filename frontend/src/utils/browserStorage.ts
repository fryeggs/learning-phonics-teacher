export const removeStorageItem = (storage: Storage, key: string) => {
  try {
    storage.removeItem(key)
    return true
  } catch {
    return false
  }
}

export const readStorageJson = <T>(storage: Storage, key: string): T | null => {
  try {
    const value = storage.getItem(key)
    if (value === null) return null
    return JSON.parse(value) as T
  } catch {
    removeStorageItem(storage, key)
    return null
  }
}

export const writeStorageJson = (storage: Storage, key: string, value: unknown) => {
  try {
    storage.setItem(key, JSON.stringify(value))
    return true
  } catch {
    return false
  }
}
