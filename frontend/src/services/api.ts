// API服务层 - 与后端API通信
import axios from 'axios'
import { readStorageJson, removeStorageItem, writeStorageJson } from '@/utils/browserStorage'
import { createGenerationGuard } from '@/utils/generationGuard'
import { isTokenExpiringSoon } from '@/utils/tokenExpiry.mjs'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api'
let accessToken: string | null = null
const credentialGeneration = createGenerationGuard()
removeStorageItem(localStorage, 'access_token')

const establishLocalCredentials = (token: string, user: unknown) => {
  const generation = credentialGeneration.advance()
  accessToken = token
  writeStorageJson(localStorage, 'user_info', user)
  return generation
}

const clearLocalCredentials = () => {
  credentialGeneration.advance()
  accessToken = null
  removeStorageItem(localStorage, 'user_info')
}
const clientConfig = {
  baseURL: API_BASE_URL,
  timeout: 10000,
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json'
  }
}

// 刷新客户端不安装认证拦截器，避免刷新请求递归触发自身。
const api = axios.create(clientConfig)
const refreshApi = axios.create(clientConfig)

// 请求拦截器 - 添加认证token
api.interceptors.request.use(
  async (config) => {
    const token = accessToken
    if (token) {
      // 检查token是否即将过期，如果是则尝试刷新
      if (isTokenExpiringSoon(token)) {
        const refresh = await refreshTokenIfNeeded()
        if (
          refresh.status === 'superseded'
          || (
            refresh.status === 'refreshed'
            && !credentialGeneration.isCurrent(refresh.generation)
          )
        ) {
          throw new axios.CanceledError('Authentication changed while refreshing')
        }
        // 获取新的token
        const newToken = accessToken
        if (newToken) {
          config.headers.Authorization = `Bearer ${newToken}`
        }
      } else {
        config.headers.Authorization = `Bearer ${token}`
      }
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器 - 处理错误
api.interceptors.response.use(
  (response) => {
    return response
  },
  async (error) => {
    if (
      error.response?.status === 401
      && error.config
      && !error.config?._retry
      && !error.config?.url?.includes('/auth/refresh')
      && !error.config?.url?.includes('/auth/login')
    ) {
      error.config._retry = true
      // Token过期，尝试刷新token
      const refresh = await refreshTokenIfNeeded()
      if (
        refresh.status === 'refreshed'
        && credentialGeneration.isCurrent(refresh.generation)
      ) {
        // 重新发送原请求
        const newToken = accessToken
        if (newToken) {
          error.config.headers.Authorization = `Bearer ${newToken}`
          return api.request(error.config)
        }
      } else if (
        refresh.status === 'failed'
        && credentialGeneration.isCurrent(refresh.generation)
      ) {
        // 刷新失败，清除本地存储并跳转到登录页
        clearLocalCredentials()
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)

// 用户认证相关API
export const authAPI = {
  // 用户注册
  register: (userData: {
    username: string
    email: string
    password: string
    full_name: string
    age: number
  }) => api.post('/auth/register', userData),

  // 用户登录
  login: (credentials: { username: string; password: string }) =>
    api.post('/auth/login', credentials),

  requestPasswordReset: (identifier: string) =>
    api.post('/auth/forgot-password', { identifier }),

  resetPassword: (token: string, newPassword: string) =>
    api.post('/auth/reset-password', { token, new_password: newPassword }),

  // 获取当前用户信息
  getCurrentUser: () => api.get('/auth/me'),

  // 登出
  logout: async () => {
    clearLocalCredentials()
    await refreshApi.post('/auth/logout')
  },

  clearLocal: clearLocalCredentials,

  // 刷新token
  refreshToken: async () => {
    const response = await refreshApi.post('/auth/refresh')
    return response.data
  }
}

// 用户管理相关API
export const usersAPI = {
  // 获取用户统计
  getStats: () => api.get('/users/stats'),

  // 获取用户资料
  getProfile: () => api.get('/users/profile'),

  // 更新用户资料
  updateProfile: (profileData: {
    email?: string
    full_name?: string
    age?: number
  }) => api.put('/users/profile', profileData),

  // 修改当前账号密码
  changePassword: (passwordData: { current_password: string; new_password: string }) =>
    api.post('/users/password', passwordData)
}

export interface AdminUserListParams {
  q?: string
  page?: number
  page_size?: number
}

export interface AdminPasswordResetRequest {
  id: number
  user_id: number
  username: string
  email: string
  full_name?: string
  status: 'pending' | 'sent' | 'expired'
  requested_at: string
  expires_at: string
}

export const adminAPI = {
  listUsers: (params: AdminUserListParams = {}) => api.get('/admin/users', { params }),
  setActive: (userId: number, isActive: boolean) =>
    api.patch(`/admin/users/${userId}/status`, { is_active: isActive }),
  setAdmin: (userId: number, isAdmin: boolean) =>
    api.patch(`/admin/users/${userId}/role`, { is_admin: isAdmin }),
  resetPassword: (userId: number, newPassword: string) =>
    api.post(`/admin/users/${userId}/reset-password`, { new_password: newPassword }),
  listPasswordResetRequests: () => api.get('/admin/password-reset-requests'),
  deleteUser: (userId: number) => api.delete(`/admin/users/${userId}`),
}

export interface StartPhonicsSessionPayload {
  session_type?: string
  target_count?: number
  learner_stage?: 'auto' | 'new' | 'some' | 'confident'
  self_report?: string
}

export interface SubmitPhonicsAnswerPayload {
  answer: string
  response_time?: number
  used_hint?: boolean
}

export interface PronunciationAttemptPayload {
  target_word: string
  transcript: string
  is_recognized: boolean
}

export interface CompleteFoundationSoundPayload {
  heard_count: number
  repetition_count: number
  blend_completed: boolean
}

export const phonicsAPI = {
  getCurriculum: () => api.get('/phonics/curriculum'),
  getRules: () => api.get('/phonics/rules'),
  search: (q: string) => api.get('/phonics/search', { params: { q } }),
  analyze: (word: string) => api.get('/phonics/analyze', { params: { word } }),
  getDashboard: (dailyGoal = 10) => api.get('/phonics/dashboard', { params: { daily_goal: dailyGoal } }),
  getProgress: () => api.get('/phonics/progress'),
  getLearningPath: () => api.get('/phonics/learning-path'),
  getFoundation: () => api.get('/phonics/foundation'),
  completeFoundationSound: (ruleId: number, payload: CompleteFoundationSoundPayload) =>
    api.post(`/phonics/foundation/${ruleId}/complete`, payload),
  startSession: (payload: StartPhonicsSessionPayload) =>
    api.post('/phonics/session/start', payload),
  getCurrentSession: () => api.get('/phonics/session/current'),
  recordPronunciationAttempt: (payload: PronunciationAttemptPayload) =>
    api.post('/phonics/pronunciation-attempts', payload),
  submitAnswer: (sessionId: string, payload: SubmitPhonicsAnswerPayload) =>
    api.post(`/phonics/session/${sessionId}/answer`, payload)
}

type RefreshOutcome =
  | { status: 'refreshed'; generation: number }
  | { status: 'failed'; generation: number }
  | { status: 'superseded' }

let activeRefresh: Promise<RefreshOutcome> | null = null

const refreshTokenIfNeeded = async (): Promise<RefreshOutcome> => {
  if (!accessToken) return { status: 'superseded' }
  if (activeRefresh) return activeRefresh
  const generation = credentialGeneration.capture()
  activeRefresh = (async (): Promise<RefreshOutcome> => {
    try {
      const response = await authAPI.refreshToken()
      const { access_token, user } = response

      if (!credentialGeneration.isCurrent(generation)) return { status: 'superseded' }
      const refreshedGeneration = establishLocalCredentials(access_token, user)

      return { status: 'refreshed', generation: refreshedGeneration }
    } catch (error) {
      if (!credentialGeneration.isCurrent(generation)) return { status: 'superseded' }
      console.error('Token refresh failed:', error)
      return { status: 'failed', generation }
    } finally {
      activeRefresh = null
    }
  })()
  return activeRefresh
}

// 工具函数
export const apiUtils = {
  // 设置认证token
  setAuthToken: (token: string) => {
    credentialGeneration.advance()
    accessToken = token
  },

  // 获取认证token
  getAuthToken: () => {
    return accessToken
  },

  // 检查是否已登录
  isAuthenticated: () => {
    return !!accessToken
  },

  // 设置用户信息
  setUserInfo: (userInfo: unknown) => {
    writeStorageJson(localStorage, 'user_info', userInfo)
  },

  // 获取用户信息
  getUserInfo: () => readStorageJson(localStorage, 'user_info')
}

export default api
