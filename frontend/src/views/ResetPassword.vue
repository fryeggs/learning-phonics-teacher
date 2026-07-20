<template>
  <AuthShell
    eyebrow="账号恢复"
    title="设置新密码"
    subtitle="使用至少 12 个字符且不包含完整用户名或邮箱的密码短语。"
    roomy-subtitle
  >
      <form v-if="token && !success" class="auth-form" @submit.prevent="submitReset">
        <label>新密码<input v-model="password" type="password" autocomplete="new-password" minlength="12" required /></label>
        <label>确认新密码<input v-model="confirmation" type="password" autocomplete="new-password" minlength="12" required /></label>
        <button type="submit" :disabled="loading">{{ loading ? '正在重置...' : '重置密码' }}</button>
      </form>

      <el-alert v-if="success" type="success" title="密码已重置，所有旧登录状态均已失效。" show-icon :closable="false" />
      <el-alert v-if="error" type="error" :title="error" show-icon :closable="false" />
      <p class="switch"><router-link to="/login">返回登录</router-link></p>
  </AuthShell>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRoute } from 'vue-router'
import AuthShell from '@/components/AuthShell.vue'
import { authAPI } from '@/services/api'
import { apiErrorMessage } from '@/utils/apiError'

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
  } catch (err: unknown) {
    error.value = apiErrorMessage(err, '重置失败，请重新申请链接。')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.switch { line-height: 1.65; }
.switch { margin-top: 18px; text-align: center; }
</style>
