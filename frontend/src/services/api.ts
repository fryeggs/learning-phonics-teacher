// API服务层 - 与后端API通信
import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api'
const clientConfig = {
  baseURL: API_BASE_URL,
  timeout: 10000,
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
    const token = localStorage.getItem('access_token')
    if (token) {
      // 检查token是否即将过期，如果是则尝试刷新
      if (await isTokenExpiringSoon(token)) {
        await refreshTokenIfNeeded()
        // 获取新的token
        const newToken = localStorage.getItem('access_token')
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
    ) {
      error.config._retry = true
      // Token过期，尝试刷新token
      const refreshSuccess = await refreshTokenIfNeeded()
      if (refreshSuccess) {
        // 重新发送原请求
        const newToken = localStorage.getItem('access_token')
        if (newToken) {
          error.config.headers.Authorization = `Bearer ${newToken}`
          return api.request(error.config)
        }
      } else {
        // 刷新失败，清除本地存储并跳转到登录页
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        localStorage.removeItem('user_info')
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

  // 获取当前用户信息
  getCurrentUser: () => api.get('/auth/me'),

  // 登出
  logout: () => {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    localStorage.removeItem('user_info')
    window.location.href = '/login'
  },

  // 刷新token
  refreshToken: async () => {
    const refreshToken = localStorage.getItem('refresh_token')
    if (!refreshToken) {
      throw new Error('No refresh token available')
    }

    const response = await refreshApi.post('/auth/refresh', { refresh_token: refreshToken })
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

export const adminAPI = {
  listUsers: (params: AdminUserListParams = {}) => api.get('/admin/users', { params }),
  setActive: (userId: number, isActive: boolean) =>
    api.patch(`/admin/users/${userId}/status`, { is_active: isActive }),
  setAdmin: (userId: number, isAdmin: boolean) =>
    api.patch(`/admin/users/${userId}/role`, { is_admin: isAdmin }),
  resetPassword: (userId: number, newPassword: string) =>
    api.post(`/admin/users/${userId}/reset-password`, { new_password: newPassword }),
  deleteUser: (userId: number) => api.delete(`/admin/users/${userId}`),
}

export interface StartPhonicsSessionPayload {
  session_type?: string
  target_count?: number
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

// Token刷新相关函数
const isTokenExpiringSoon = async (token: string): Promise<boolean> => {
  try {
    const payload = JSON.parse(atob(token.split('.')[1]))
    const exp = payload.exp * 1000 // 转换为毫秒
    const now = Date.now()
    const timeUntilExpire = exp - now

    // 如果token在1小时内过期，返回true
    return timeUntilExpire < 60 * 60 * 1000
  } catch (error) {
    return true // 如果解析失败，认为token无效
  }
}

const refreshTokenIfNeeded = async (): Promise<boolean> => {
  try {
    const refreshToken = localStorage.getItem('refresh_token')
    if (!refreshToken) {
      return false
    }

    const response = await authAPI.refreshToken()
    const { access_token, refresh_token, user } = response

    // 保存新的tokens
    localStorage.setItem('access_token', access_token)
    localStorage.setItem('refresh_token', refresh_token)
    localStorage.setItem('user_info', JSON.stringify(user))

    return true
  } catch (error) {
    console.error('Token refresh failed:', error)
    return false
  }
}

// 工具函数
export const apiUtils = {
  // 设置认证token
  setAuthToken: (token: string) => {
    localStorage.setItem('access_token', token)
  },

  // 设置刷新token
  setRefreshToken: (token: string) => {
    localStorage.setItem('refresh_token', token)
  },

  // 获取认证token
  getAuthToken: () => {
    return localStorage.getItem('access_token')
  },

  // 获取刷新token
  getRefreshToken: () => {
    return localStorage.getItem('refresh_token')
  },

  // 检查是否已登录
  isAuthenticated: () => {
    return !!localStorage.getItem('access_token')
  },

  // 设置用户信息
  setUserInfo: (userInfo: any) => {
    localStorage.setItem('user_info', JSON.stringify(userInfo))
  },

  // 获取用户信息
  getUserInfo: () => {
    const userInfo = localStorage.getItem('user_info')
    return userInfo ? JSON.parse(userInfo) : null
  }
}

export default api
