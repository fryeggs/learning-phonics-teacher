// 用户认证状态管理
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authAPI, apiUtils, usersAPI } from '@/services/api'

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

  // 计算属性
  const isAuthenticated = computed(() => !!user.value && apiUtils.isAuthenticated())
  const userProgress = computed(() => ({
    totalLearned: user.value?.total_learned || 0,
    studyDays: user.value?.study_days || 0,
    streakDays: user.value?.streak_days || 0,
    totalPoints: user.value?.total_points || 0
  }))

  // 动作
  const login = async (credentials: { username: string; password: string }) => {
    try {
      isLoading.value = true
      error.value = null

      const response = await authAPI.login(credentials)
      const { access_token, user: userData } = response.data

      apiUtils.setAuthToken(access_token)
      apiUtils.setUserInfo(userData)
      user.value = userData

      return { success: true }
    } catch (err: any) {
      error.value = err.response?.data?.detail || '登录失败'
      return { success: false, error: error.value }
    } finally {
      isLoading.value = false
    }
  }

  const register = async (userData: {
    username: string
    email: string
    password: string
    full_name: string
    age: number
  }) => {
    try {
      isLoading.value = true
      error.value = null

      await authAPI.register(userData)

      // 注册成功后自动登录
      return await login({
        username: userData.username,
        password: userData.password
      })
    } catch (err: any) {
      error.value = err.response?.data?.detail || '注册失败'
      return { success: false, error: error.value }
    } finally {
      isLoading.value = false
    }
  }

  const logout = async () => {
    user.value = null
    await authAPI.logout()
    window.location.href = '/login'
  }

  const getCurrentUser = async () => {
    try {
      if (!apiUtils.isAuthenticated()) {
        return { success: false, error: '未登录' }
      }

      const response = await authAPI.getCurrentUser()
      user.value = response.data
      apiUtils.setUserInfo(response.data)

      return { success: true }
    } catch (err: any) {
      error.value = err.response?.data?.detail || '获取用户信息失败'
      return { success: false, error: error.value }
    }
  }

  const refreshUserProgress = async () => {
    try {
      if (!user.value) return

      const response = await authAPI.getCurrentUser()
      if (response.data) {
        user.value = { ...user.value, ...response.data }
        apiUtils.setUserInfo(user.value)
      }
    } catch (err) {
      console.warn('刷新用户进度失败:', err)
    }
  }

  const updateUserInfo = (newUserInfo: Partial<User>) => {
    if (user.value) {
      user.value = { ...user.value, ...newUserInfo }
      apiUtils.setUserInfo(user.value)
    }
  }

  const saveProfile = async (profile: { email?: string; full_name?: string; age?: number }) => {
    try {
      isLoading.value = true
      error.value = null
      const response = await usersAPI.updateProfile(profile)
      user.value = response.data
      apiUtils.setUserInfo(response.data)
      return { success: true, data: response.data }
    } catch (err: any) {
      error.value = err.response?.data?.detail || '保存账号资料失败'
      return { success: false, error: error.value }
    } finally {
      isLoading.value = false
    }
  }

  const changePassword = async (currentPassword: string, newPassword: string) => {
    try {
      isLoading.value = true
      error.value = null
      await usersAPI.changePassword({
        current_password: currentPassword,
        new_password: newPassword,
      })
      authAPI.clearLocal()
      user.value = null
      return { success: true }
    } catch (err: any) {
      error.value = err.response?.data?.detail || '修改密码失败'
      return { success: false, error: error.value }
    } finally {
      isLoading.value = false
    }
  }

  // 刷新令牌仅存在 HttpOnly Cookie；页面重载时换取新的内存访问令牌。
  const initializeAuth = async () => {
    try {
      const session = await authAPI.refreshToken()
      apiUtils.setAuthToken(session.access_token)
      apiUtils.setUserInfo(session.user)
      user.value = session.user
    } catch {
      authAPI.clearLocal()
      user.value = null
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
