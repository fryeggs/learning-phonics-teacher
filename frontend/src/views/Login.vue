<template>
  <main class="auth-page">
    <section class="auth-card">
      <p class="eyebrow">欢迎回来</p>
      <h1>自然拼读英语老师</h1>
      <p class="subtitle">登录后继续学习读音、拼写和复习任务。</p>

      <form class="auth-form" @submit.prevent="handleLogin">
        <label>
          用户名或邮箱
          <input v-model="loginForm.username" type="text" autocomplete="username" autofocus required />
        </label>
        <label>
          密码
          <span class="password-field">
            <input
              v-model="loginForm.password"
              :type="showPassword ? 'text' : 'password'"
              autocomplete="current-password"
              @keyup="updateCapsLock"
              @keydown="updateCapsLock"
              @blur="capsLockOn = false"
              required
            />
            <button class="visibility" type="button" @click="showPassword = !showPassword">
              {{ showPassword ? '隐藏' : '显示' }}
            </button>
          </span>
          <small v-if="capsLockOn" class="field-warning">大写锁定已开启</small>
        </label>
        <router-link class="forgot-link" to="/forgot-password">忘记密码？</router-link>
        <button type="submit" :disabled="authStore.isLoading">
          {{ authStore.isLoading ? '正在登录...' : '登录' }}
        </button>
      </form>

      <p class="switch">
        还没有学习账号？
        <router-link to="/register">立即创建</router-link>
      </p>

      <el-alert v-if="authStore.error || localError" type="error" :title="localError || authStore.error || ''" show-icon />
    </section>
  </main>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()
const localError = ref<string | null>(null)
const showPassword = ref(false)
const capsLockOn = ref(false)

const loginForm = reactive({
  username: '',
  password: ''
})

const handleLogin = async () => {
  localError.value = null
  authStore.clearError()
  if (!loginForm.username.trim() || !loginForm.password.trim()) {
    localError.value = '请输入用户名和密码。'
    return
  }
  const result = await authStore.login({
    username: loginForm.username.trim(),
    password: loginForm.password
  })
  if (result.success) {
    router.push('/dashboard')
  } else {
    localError.value = result.error || '登录失败。'
  }
}

const updateCapsLock = (event: KeyboardEvent) => {
  capsLockOn.value = event.getModifierState('CapsLock')
}
</script>

<style scoped>
.auth-page {
  min-height: 100vh;
  display: grid;
  place-items: center;
  padding: 24px;
  background: #f8fafc;
}

.auth-card {
  width: min(420px, 100%);
  border: 1px solid #dbe3ef;
  border-radius: 8px;
  background: #fff;
  padding: 28px;
}

.eyebrow {
  margin: 0;
  color: #0369a1;
  font-weight: 700;
}

h1 {
  margin: 8px 0;
  color: #0f172a;
}

.subtitle,
.switch {
  color: #64748b;
}

.auth-form {
  display: grid;
  gap: 14px;
  margin: 22px 0;
}

label {
  display: grid;
  gap: 7px;
  color: #334155;
  font-weight: 700;
}

input {
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  padding: 12px;
  font: inherit;
}

.password-field {
  display: grid;
  grid-template-columns: 1fr auto;
  align-items: stretch;
}

.password-field input {
  min-width: 0;
  border-radius: 8px 0 0 8px;
}

.visibility {
  border-radius: 0 8px 8px 0;
  padding-inline: 14px;
  background: #e2e8f0;
  color: #334155;
}

.forgot-link {
  justify-self: end;
  color: #0369a1;
  font-weight: 700;
}

.field-warning {
  color: #b45309;
}

button {
  border: 0;
  border-radius: 8px;
  padding: 12px;
  background: #2563eb;
  color: #fff;
  font-weight: 700;
  cursor: pointer;
}

button:disabled {
  opacity: 0.7;
}
</style>
