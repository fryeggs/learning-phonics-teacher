<template>
  <AuthShell
    eyebrow="开始学习"
    title="创建学习账号"
    subtitle="系统会记录自然拼读规则、读写证据和复习安排。"
    max-width="520px"
  >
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
  </AuthShell>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import AuthShell from '@/components/AuthShell.vue'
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
.switch {
  color: #64748b;
}

.auth-form {
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

button {
  grid-column: 1 / -1;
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
