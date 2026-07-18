<template>
  <main class="auth-page">
    <section class="auth-card">
      <p class="eyebrow">账号恢复</p>
      <h1>设置新密码</h1>
      <p class="subtitle">使用至少 12 个字符且不包含完整用户名或邮箱的密码短语。</p>

      <form v-if="token && !success" class="auth-form" @submit.prevent="submitReset">
        <label>新密码<input v-model="password" type="password" autocomplete="new-password" minlength="12" required /></label>
        <label>确认新密码<input v-model="confirmation" type="password" autocomplete="new-password" minlength="12" required /></label>
        <button type="submit" :disabled="loading">{{ loading ? '正在重置...' : '重置密码' }}</button>
      </form>

      <el-alert v-if="success" type="success" title="密码已重置，所有旧登录状态均已失效。" show-icon :closable="false" />
      <el-alert v-if="error" type="error" :title="error" show-icon :closable="false" />
      <p class="switch"><router-link to="/login">返回登录</router-link></p>
    </section>
  </main>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRoute } from 'vue-router'
import { authAPI } from '@/services/api'

const route = useRoute()
const token = typeof route.query.token === 'string' ? route.query.token : ''
const password = ref('')
const confirmation = ref('')
const loading = ref(false)
const success = ref(false)
const error = ref(token ? '' : '重置链接缺少必要信息，请重新申请。')

const submitReset = async () => {
  error.value = ''
  if (password.value !== confirmation.value) {
    error.value = '两次输入的新密码不一致。'
    return
  }
  if (password.value.length < 12) {
    error.value = '新密码至少需要 12 个字符。'
    return
  }
  loading.value = true
  try {
    await authAPI.resetPassword(token, password.value)
    password.value = ''
    confirmation.value = ''
    success.value = true
  } catch (err: any) {
    error.value = err.response?.data?.detail || '重置失败，请重新申请链接。'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.auth-page { min-height: 100vh; display: grid; place-items: center; padding: 24px; background: #f8fafc; }
.auth-card { width: min(460px, 100%); border: 1px solid #dbe3ef; border-radius: 8px; background: #fff; padding: 28px; }
.eyebrow { margin: 0; color: #0369a1; font-weight: 700; }
h1 { margin: 8px 0; color: #0f172a; }
.subtitle, .switch { color: #64748b; line-height: 1.65; }
.auth-form { display: grid; gap: 14px; margin: 22px 0; }
label { display: grid; gap: 7px; color: #334155; font-weight: 700; }
input { border: 1px solid #cbd5e1; border-radius: 8px; padding: 12px; font: inherit; }
button { border: 0; border-radius: 8px; padding: 12px; background: #2563eb; color: #fff; font-weight: 700; cursor: pointer; }
button:disabled { opacity: .7; }
.switch { margin-top: 18px; text-align: center; }
</style>
