// 用户认证状态管理
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authAPI, apiUtils, usersAPI } from '@/services/api'
import { createAsyncActionRunner } from '@/utils/asyncAction'
import { createAuthIdentityState } from '@/stores/authIdentityState'

export interface User {
  id: number
  username: string
  email: string
  full_name: string
  age: number
  total_learned: number
  study_days: number
  total_study_time: number
  streak_days: number
  total_points: number
  is_active: boolean
  is_admin: boolean
  created_at: string
  last_login?: string
}

export const useAuthStore = defineStore('auth', () => {
  // 状态
  const user = ref<User | null>(null)
  const isLoading = ref(false)
  const error = ref<string | null>(null)
  const run = createAsyncActionRunner(isLoading, error)
  const identity = createAuthIdentityState(user)

  // 计算属性
  const isAuthenticated = computed(() => !!user.value && apiUtils.isAuthenticated())
  const userProgress = computed(() => ({
    totalLearned: user.value?.total_learned || 0,
    studyDays: user.value?.study_days || 0,
    streakDays: user.value?.streak_days || 0,
    totalPoints: user.value?.total_points || 0
  }))

  const applyAuthenticatedSession = (
    request: number,
    session: { access_token: string; user: User },
  ) => {
    if (!identity.isCurrent(request)) return false
    apiUtils.setAuthToken(session.access_token)
    apiUtils.setUserInfo(session.user)
    return identity.replace(request, session.user)
  }

  // 动作
  const login = async (credentials: { username: string; password: string }) => {
    const request = identity.beginReplacement()
    return run(async () => {
      const response = await authAPI.login(credentials)
      applyAuthenticatedSession(request, response.data)
    }, '登录失败')
  }

  const register = async (userData: {
    username: string
    email: string
    password: string
    full_name: string
    age: number
  }) => {
    const registration = await run(async () => {
      await authAPI.register(userData)
    }, '注册失败')
    if (!registration.success) return registration

    // 注册成功后自动登录，并保留登录动作原有的返回契约。
    return login({
      username: userData.username,
      password: userData.password
    })
  }

  const logout = async () => {
    identity.clear()
    try {
      await authAPI.logout()
    } catch {
      // Local credentials are already cleared; server expiry remains the fallback.
    } finally {
      window.location.href = '/login'
    }
  }

  const getCurrentUser = async () => {
    if (!apiUtils.isAuthenticated()) {
      return { success: false, error: '未登录' }
    }
    const request = identity.capture()
    return run(
      async () => {
        const response = await authAPI.getCurrentUser()
        if (identity.replace(request, response.data)) apiUtils.setUserInfo(response.data)
      },
      '获取用户信息失败',
      { trackLoading: false },
    )
  }

  const refreshUserProgress = async () => {
    try {
      if (!user.value) return
      const request = identity.capture()

      const response = await authAPI.getCurrentUser()
      if (response.data && identity.isCurrent(request) && user.value) {
        const updatedUser = { ...user.value, ...response.data }
        identity.replace(request, updatedUser)
        apiUtils.setUserInfo(updatedUser)
      }
    } catch (err) {
      console.warn('刷新用户进度失败:', err)
    }
  }

  const updateUserInfo = (newUserInfo: Partial<User>) => {
    if (user.value) {
      const request = identity.capture()
      const updatedUser = { ...user.value, ...newUserInfo }
      identity.replace(request, updatedUser)
      apiUtils.setUserInfo(updatedUser)
    }
  }

  const saveProfile = async (profile: { email?: string; full_name?: string; age?: number }) => {
    const request = identity.capture()
    return run(async () => {
      const response = await usersAPI.updateProfile(profile)
      if (identity.replace(request, response.data)) apiUtils.setUserInfo(response.data)
      return response.data as User
    }, '保存账号资料失败')
  }

  const changePassword = async (currentPassword: string, newPassword: string) => {
    const request = identity.capture()
    return run(async () => {
      await usersAPI.changePassword({
        current_password: currentPassword,
        new_password: newPassword,
      })
      if (!identity.isCurrent(request)) return
      authAPI.clearLocal()
      identity.clear()
    }, '修改密码失败')
  }

  // 刷新令牌仅存在 HttpOnly Cookie；页面重载时换取新的内存访问令牌。
  const initializeAuth = async () => {
    const request = identity.beginReplacement()
    try {
      const session = await authAPI.refreshToken()
      applyAuthenticatedSession(request, session)
    } catch {
      if (!identity.isCurrent(request)) return
      authAPI.clearLocal()
      identity.clear()
    }
  }

  const clearError = () => {
    error.value = null
  }

  return {
    user,
    isLoading,
    error,
    isAuthenticated,
    userProgress,
    login,
    register,
    logout,
    getCurrentUser,
    refreshUserProgress,
    updateUserInfo,
    saveProfile,
    changePassword,
    initializeAuth,
    clearError
  }
})
