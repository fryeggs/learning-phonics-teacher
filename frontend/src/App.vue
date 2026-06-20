<script setup lang="ts">
import { RouterView } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import AppLayout from '@/components/AppLayout.vue'

const authStore = useAuthStore()
</script>

<template>
  <div id="app">
    <!-- 如果用户已登录，显示带导航的布局 -->
    <AppLayout v-if="authStore.isAuthenticated">
      <RouterView />
    </AppLayout>

    <!-- 如果用户未登录，直接显示页面内容（登录/注册页面） -->
    <RouterView v-else />
  </div>
</template>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body {
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', '微软雅黑', Arial, sans-serif;
  background-color: #f0f4f0;  /* 护眼绿色背景 */
  width: 100%;
  overflow-x: hidden;
}

#app {
  min-height: 100vh;
  width: 100% !important;
  max-width: none !important;
}

/* 全局容器宽度重置 */
.container, .main-container, .header-container, .footer-container,
.dashboard, .characters-page, .study-page, .page-container {
  width: 100% !important;
  max-width: none !important;
}

.page-container {
  padding: 20px;
  width: 100% !important;
  max-width: none !important;
  margin: 0;
}

/* Element Plus 样式覆盖 */
.el-card {
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  background-color: #f8faf8;  /* 护眼色卡片背景 */
}

.el-button {
  border-radius: 6px;
}

.el-input__wrapper {
  border-radius: 6px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .page-container {
    padding: 16px;
  }
}
</style>
