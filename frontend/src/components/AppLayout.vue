<template>
  <div class="app-layout">
    <header class="app-header">
      <div class="header-container">
        <router-link to="/dashboard" class="brand">
          <span class="brand-mark">Aa</span>
          <span>自然拼读英语老师</span>
        </router-link>

        <nav class="nav-menu">
          <router-link v-for="item in navItems" :key="item.path" :to="item.path" class="nav-item">
            <el-icon><component :is="item.icon" /></el-icon>
            <span>{{ item.label }}</span>
          </router-link>
        </nav>

        <el-dropdown @command="handleCommand">
          <button class="user-button" type="button">
            <el-icon><User /></el-icon>
            <span>{{ authStore.user?.full_name || authStore.user?.username }}</span>
            <el-icon><ArrowDown /></el-icon>
          </button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="profile">个人资料</el-dropdown-item>
              <el-dropdown-item command="settings">设置</el-dropdown-item>
              <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </header>

    <div v-if="!isSecureContext" class="system-banner warning" role="alert">
      当前是 HTTP 页面，浏览器不能开麦。
      <a v-if="securePageUrl" :href="securePageUrl">切换到 HTTPS 安全学习入口</a>
    </div>
    <div v-if="updateAvailable" class="system-banner update" role="status">
      学习老师已有新版本，刷新后再继续，避免旧页面与新课程不一致。
      <button type="button" @click="reloadApp">刷新到新版本</button>
    </div>

    <main class="app-main">
      <slot />
    </main>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowDown, Checked, Collection, DataLine, House, Reading, User, UserFilled } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()
const isSecureContext = window.isSecureContext
const secureAppUrl = String(import.meta.env.VITE_SECURE_APP_URL || '')
const securePageUrl = computed(() => secureAppUrl ? new URL(route.fullPath, secureAppUrl).toString() : '')
const currentBuildId = String(import.meta.env.VITE_APP_BUILD_ID || '')
const updateAvailable = ref(false)
let updateTimer: number | null = null

const checkForUpdate = async () => {
  if (!currentBuildId || updateAvailable.value) return
  try {
    const response = await fetch(`/version.json?t=${Date.now()}`, { cache: 'no-store' })
    if (!response.ok) return
    const latest = await response.json()
    updateAvailable.value = Boolean(latest.buildId && latest.buildId !== currentBuildId)
  } catch {
    // Offline learning should continue without an update interruption.
  }
}

const reloadApp = () => window.location.reload()
const checkWhenVisible = () => { if (document.visibilityState === 'visible') void checkForUpdate() }

onMounted(() => {
  void checkForUpdate()
  updateTimer = window.setInterval(checkForUpdate, 60000)
  document.addEventListener('visibilitychange', checkWhenVisible)
})

onUnmounted(() => {
  if (updateTimer !== null) window.clearInterval(updateTimer)
  document.removeEventListener('visibilitychange', checkWhenVisible)
})

const navItems = computed(() => {
  const items = [
  { path: '/dashboard', label: '学习首页', icon: House },
  { path: '/study', label: '开始学习', icon: Reading },
  { path: '/diagnostic', label: '学习诊断', icon: Checked },
  { path: '/rules', label: '规则库', icon: Collection },
  { path: '/progress', label: '学习进度', icon: DataLine }
  ]
  if (authStore.user?.is_admin) {
    items.push({ path: '/admin/users', label: '账号管理', icon: UserFilled })
  }
  return items
})

const handleCommand = (command: string) => {
  if (command === 'profile') {
    router.push('/profile')
    return
  }
  if (command === 'settings') {
    router.push('/settings')
    return
  }
  if (command === 'logout') {
    authStore.logout()
    ElMessage.success({ message: '已退出登录', duration: 1000 })
  }
}
</script>

<style scoped>
.app-layout {
  min-height: 100vh;
  background: #f6f7fb;
  color: #1f2937;
}

.app-header {
  position: sticky;
  top: 0;
  z-index: 10;
  border-bottom: 1px solid #d9e2ec;
  background: #ffffff;
}

.header-container {
  min-height: 64px;
  padding: 0 24px;
  display: flex;
  align-items: center;
  gap: 28px;
}

.brand {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  color: #172554;
  font-weight: 700;
  text-decoration: none;
  white-space: nowrap;
}

.brand-mark {
  width: 38px;
  height: 38px;
  display: inline-grid;
  place-items: center;
  border-radius: 8px;
  background: #dbeafe;
  color: #1d4ed8;
}

.nav-menu {
  display: flex;
  gap: 8px;
  flex: 1;
}

.nav-item {
  flex: 0 0 auto;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  border-radius: 8px;
  color: #475569;
  text-decoration: none;
  white-space: nowrap;
}

.nav-item.router-link-active {
  background: #e0f2fe;
  color: #0369a1;
}

.user-button {
  border: 1px solid #cbd5e1;
  background: #ffffff;
  color: #334155;
  border-radius: 8px;
  padding: 8px 10px;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
}

.app-main {
  width: 100%;
  padding: 24px;
}

.system-banner {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 8px;
  padding: 9px 16px;
  text-align: center;
  font-size: 14px;
  font-weight: 750;
}

.system-banner.warning { background: #fff7ed; color: #9a3412; }
.system-banner.update { background: #eff6ff; color: #1e3a8a; }
.system-banner a, .system-banner button { color: inherit; font-weight: 850; }
.system-banner button { border: 0; background: transparent; cursor: pointer; text-decoration: underline; }

@media (max-width: 820px) {
  .header-container {
    flex-wrap: wrap;
    padding: 12px 16px;
  }

  .nav-menu {
    order: 3;
    flex: 0 0 100%;
    width: 100%;
    overflow-x: auto;
    padding-bottom: 2px;
  }

  .nav-item {
    padding: 8px 9px;
    gap: 5px;
    font-size: 14px;
  }

  .app-main {
    padding: 16px;
  }

  .system-banner { align-items: flex-start; flex-direction: column; }
}
</style>
