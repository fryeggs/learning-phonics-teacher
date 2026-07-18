<template>
  <main class="auth-page">
    <section class="auth-card">
      <p class="eyebrow">开始学习</p>
      <h1>创建学习账号</h1>
      <p class="subtitle">系统会记录自然拼读规则、读写证据和复习安排。</p>

      <form class="auth-form" @submit.prevent="handleRegister">
        <label>
          用户名
          <input v-model="form.username" type="text" required />
        </label>
        <label>
          邮箱
          <input v-model="form.email" type="email" required />
        </label>
        <label>
          显示名称
          <input v-model="form.full_name" type="text" required />
        </label>
        <label>
          年龄
          <input v-model.number="form.age" type="number" min="1" max="150" required />
        </label>
        <label>
          密码
          <input v-model="form.password" type="password" autocomplete="new-password" minlength="12" required />
        </label>
        <label>
          确认密码
          <input v-model="form.confirmPassword" type="password" autocomplete="new-password" minlength="12" required />
        </label>
        <small class="password-tip">密码至少 12 个字符，且不要包含完整用户名或邮箱。</small>
        <button type="submit" :disabled="authStore.isLoading">
          {{ authStore.isLoading ? '正在创建...' : '创建账号' }}
        </button>
      </form>

      <p class="switch">
        已经有账号？
        <router-link to="/login">登录</router-link>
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

const form = reactive({
  username: '',
  email: '',
  full_name: '',
  age: 9,
  password: '',
  confirmPassword: ''
})

const handleRegister = async () => {
  localError.value = null
  authStore.clearError()
  if (form.password !== form.confirmPassword) {
    localError.value = '两次输入的密码不一致。'
    return
  }
  if (form.password.length < 12) {
    localError.value = '密码至少需要 12 个字符。'
    return
  }
  const result = await authStore.register({
    username: form.username.trim(),
    email: form.email.trim(),
    full_name: form.full_name.trim(),
    age: form.age,
    password: form.password
  })
  if (result.success) {
    router.push('/dashboard')
  } else {
    localError.value = result.error || '注册失败。'
  }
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
  width: min(520px, 100%);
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
  grid-template-columns: repeat(2, minmax(0, 1fr));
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

button {
  grid-column: 1 / -1;
  border: 0;
  border-radius: 8px;
  padding: 12px;
  background: #2563eb;
  color: #fff;
  font-weight: 700;
  cursor: pointer;
}

.password-tip {
  grid-column: 1 / -1;
  color: #64748b;
}

@media (max-width: 620px) {
  .auth-form {
    grid-template-columns: 1fr;
  }
}
</style>
