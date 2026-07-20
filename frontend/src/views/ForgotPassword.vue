<template>
  <AuthShell
    eyebrow="账号恢复"
    title="忘记密码"
    subtitle="输入注册时使用的用户名或邮箱。若邮件服务暂未配置，申请会出现在管理员的账号管理页。"
    roomy-subtitle
  >
      <form class="auth-form" @submit.prevent="submitRequest">
        <label>
          用户名或邮箱
          <input v-model.trim="identifier" type="text" autocomplete="username" autofocus required />
        </label>
        <button type="submit" :disabled="loading">
          {{ loading ? '正在提交...' : '发送重置申请' }}
        </button>
      </form>

      <el-alert v-if="message" type="success" :title="message" show-icon :closable="false" />
      <el-alert v-if="error" type="error" :title="error" show-icon :closable="false" />
      <p class="switch"><router-link to="/login">返回登录</router-link></p>
  </AuthShell>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import AuthShell from '@/components/AuthShell.vue'
import { authAPI } from '@/services/api'
import { apiErrorMessage } from '@/utils/apiError'

const identifier = ref('')
const loading = ref(false)
const message = ref('')
const error = ref('')

const submitRequest = async () => {
  loading.value = true
  message.value = ''
  error.value = ''
  try {
    const response = await authAPI.requestPasswordReset(identifier.value)
    message.value = response.data.message
    identifier.value = ''
  } catch (err: unknown) {
    error.value = apiErrorMessage(err, '申请提交失败，请稍后再试。')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.switch { line-height: 1.65; }
.switch { margin-top: 18px; text-align: center; }
</style>
