<template>
  <main class="auth-page">
    <section class="auth-card">
      <p class="eyebrow">账号恢复</p>
      <h1>忘记密码</h1>
      <p class="subtitle">
        输入注册时使用的用户名或邮箱。若邮件服务暂未配置，申请会出现在管理员的账号管理页。
      </p>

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
    </section>
  </main>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { authAPI } from '@/services/api'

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
  } catch (err: any) {
    error.value = err.response?.data?.detail || '申请提交失败，请稍后再试。'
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
