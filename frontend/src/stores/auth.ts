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
  current_level: number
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
  const userLevel = computed(() => user.value?.current_level || 1)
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
      const { access_token, refresh_token, user: userData } = response.data

      // 保存token和用户信息
      apiUtils.setAuthToken(access_token)
      apiUtils.setRefreshToken(refresh_token)
      apiUtils.setUserInfo(userData)
      user.value = userData

      return { success: true }
    } catch (err: any) {
      console.error('=== authStore.login 错误详情 ===')
      console.error('完整错误对象:', err)
      console.error('err.response:', err.response)
      console.error('err.response?.data:', err.response?.data)
      console.error('err.response?.data?.detail:', err.response?.data?.detail)
      console.error('err.message:', err.message)

      error.value = err.response?.data?.detail || '登录失败'
      console.error('设置的错误信息:', error.value)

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

      const response = await authAPI.register(userData)
      const newUser = response.data

      // 注册成功后自动登录
      const loginResult = await login({
        username: userData.username,
        password: userData.password
      })

      return loginResult
    } catch (err: any) {
      error.value = err.response?.data?.detail || '注册失败'
      return { success: false, error: error.value }
    } finally {
      isLoading.value = false
    }
  }

  const logout = () => {
    user.value = null
    authAPI.logout()
  }

  const getCurrentUser = async () => {
    try {
      if (!apiUtils.isAuthenticated()) {
        return { success: false, error: '未登录' }
      }

      const response = await authAPI.getCurrentUser()
      user.value = response.data
      apiUtils.setUserInfo(response.data)

      // 强制刷新用户进度数据
      await refreshUserProgress()

      return { success: true }
    } catch (err: any) {
      error.value = err.response?.data?.detail || '获取用户信息失败'
      return { success: false, error: error.value }
    }
  }

  const refreshUserProgress = async () => {
    try {
      if (!user.value) return

      // 重新获取最新的用户信息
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
      return { success: true }
    } catch (err: any) {
      error.value = err.response?.data?.detail || '修改密码失败'
      return { success: false, error: error.value }
    } finally {
      isLoading.value = false
    }
  }

  // 初始化用户信息（从本地存储恢复）
  const initializeAuth = () => {
    const savedUser = apiUtils.getUserInfo()
    if (savedUser && apiUtils.isAuthenticated()) {
      user.value = savedUser
    }
  }

  const clearError = () => {
    error.value = null
  }

  return {
    // 状态
    user,
    isLoading,
    error,

    // 计算属性
    isAuthenticated,
    userLevel,
    userProgress,

    // 动作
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
