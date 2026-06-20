<template>
  <section class="simple-page">
    <h1>个人资料</h1>
    <dl>
      <dt>姓名</dt>
      <dd>{{ authStore.user?.full_name || authStore.user?.username }}</dd>
      <dt>邮箱</dt>
      <dd>{{ authStore.user?.email }}</dd>
      <dt>学习目标</dt>
      <dd>自然拼读、见词能读、听音能写</dd>
    </dl>
  </section>
</template>

<script setup lang="ts">
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
</script>

<style scoped>
.simple-page {
  border: 1px solid #dbe3ef;
  border-radius: 8px;
  background: #fff;
  padding: 24px;
}

h1 {
  margin: 0 0 18px;
}

dl {
  display: grid;
  grid-template-columns: 120px 1fr;
  gap: 10px;
}

dt {
  color: #64748b;
}

dd {
  margin: 0;
  color: #0f172a;
  font-weight: 700;
}
</style>
