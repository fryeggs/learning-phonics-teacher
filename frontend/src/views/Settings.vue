<template>
  <section class="settings-page">
    <header>
      <p class="eyebrow">学习者设置</p>
      <h1>设置</h1>
    </header>

    <el-tabs v-model="activeTab" class="settings-tabs">
      <el-tab-pane label="账号资料" name="account">
        <form class="settings-form" @submit.prevent="saveAccount">
          <div class="section-heading">
            <h2>账号资料</h2>
            <p>用户名用于登录，暂不支持修改。</p>
          </div>
          <label>用户名<input :value="authStore.user?.username" disabled /></label>
          <label>显示名称<input v-model.trim="profile.full_name" maxlength="100" required /></label>
          <label>邮箱<input v-model.trim="profile.email" type="email" required /></label>
          <label>年龄<input v-model.number="profile.age" type="number" min="1" max="150" required /></label>
          <div class="actions">
            <el-button type="primary" native-type="submit" :loading="authStore.isLoading">保存账号资料</el-button>
          </div>
        </form>

        <form class="settings-form security" @submit.prevent="savePassword">
          <div class="section-heading">
            <h2>修改密码</h2>
            <p>至少 12 个字符；修改成功后，所有设备都需要使用新密码重新登录。</p>
          </div>
          <label>当前密码<input v-model="password.current" type="password" autocomplete="current-password" required /></label>
          <label>新密码<input v-model="password.next" type="password" autocomplete="new-password" minlength="12" required /></label>
          <label>确认新密码<input v-model="password.confirm" type="password" autocomplete="new-password" minlength="12" required /></label>
          <div class="actions">
            <el-button native-type="submit" :loading="authStore.isLoading">修改密码</el-button>
          </div>
        </form>
      </el-tab-pane>

      <el-tab-pane label="学习与发音" name="learning">
        <section class="settings-form">
          <div class="section-heading">
            <h2>学习与发音</h2>
            <p>这些偏好只保存在当前浏览器，不会改变课程判断标准。</p>
          </div>
          <label>
            单词朗读速度：{{ preferences.speechRate.toFixed(2) }} 倍
            <el-slider v-model="preferences.speechRate" :min="0.6" :max="1" :step="0.02" show-stops />
          </label>
          <label>
            每日练习题数：{{ preferences.dailyGoal }} 题
            <el-slider v-model="preferences.dailyGoal" :min="5" :max="60" :step="5" show-stops />
          </label>
          <div class="switch-row">
            <span><b>突出显示国际音标</b><small>音标始终保留；关闭后只降低视觉强调，不会隐藏。</small></span>
            <el-switch v-model="preferences.showIpa" />
          </div>
          <div class="preview">
            <span>试听当前速度</span>
            <AudioPlayer text="pat" label="播放 pat" title="试听当前朗读速度" />
          </div>
        </section>
      </el-tab-pane>
    </el-tabs>
  </section>
</template>

<script setup lang="ts">
import { reactive, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'
import AudioPlayer from '@/components/AudioPlayer.vue'
import { useAuthStore } from '@/stores/auth'
import { usePreferencesStore } from '@/stores/preferences'

const authStore = useAuthStore()
const router = useRouter()
const preferences = usePreferencesStore()
const activeTab = ref('account')
const profile = reactive({ full_name: '', email: '', age: 9 })
const password = reactive({ current: '', next: '', confirm: '' })

watch(() => authStore.user, (user) => {
  if (!user) return
  profile.full_name = user.full_name || user.username
  profile.email = user.email
  profile.age = user.age || 9
}, { immediate: true })

const saveAccount = async () => {
  const result = await authStore.saveProfile(profile)
  if (result.success) ElMessage.success('账号资料已保存')
  else ElMessage.error(result.error || '保存失败')
}

const savePassword = async () => {
  if (password.next !== password.confirm) {
    ElMessage.error('两次输入的新密码不一致')
    return
  }
  if (password.next.length < 12) {
    ElMessage.error('新密码至少需要 12 个字符')
    return
  }
  const result = await authStore.changePassword(password.current, password.next)
  if (!result.success) {
    ElMessage.error(result.error || '修改密码失败')
    return
  }
  password.current = ''
  password.next = ''
  password.confirm = ''
  ElMessage.success('密码修改成功，请重新登录')
  await router.push('/login')
}
</script>

<style scoped>
.settings-page {
  width: min(900px, 100%);
  margin: 0 auto;
  display: grid;
  gap: 18px;
}

.eyebrow {
  margin: 0;
  color: #0369a1;
  font-weight: 700;
}

h1,
h2,
p {
  margin: 0;
}

h1 {
  margin-top: 4px;
  color: #0f172a;
}

.settings-tabs {
  background: #fff;
  border: 1px solid #dbe3ef;
  border-radius: 8px;
  padding: 4px 20px 22px;
}

.settings-form {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px 20px;
  padding: 18px 0;
}

.security {
  border-top: 1px solid #dbe3ef;
}

.section-heading,
.actions,
.switch-row,
.preview {
  grid-column: 1 / -1;
}

.section-heading p,
.switch-row small {
  color: #64748b;
  margin-top: 5px;
}

label {
  display: grid;
  gap: 7px;
  color: #334155;
  font-weight: 700;
}

input {
  min-width: 0;
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  padding: 11px 12px;
  font: inherit;
}

input:disabled {
  background: #f1f5f9;
  color: #64748b;
}

.switch-row,
.preview {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  border-top: 1px solid #e2e8f0;
  padding-top: 16px;
}

.switch-row span {
  display: grid;
}

@media (max-width: 640px) {
  .settings-form {
    grid-template-columns: 1fr;
  }
}
</style>
