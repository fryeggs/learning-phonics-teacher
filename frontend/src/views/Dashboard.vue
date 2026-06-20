<template>
  <section class="page">
    <div class="page-header">
      <div>
        <p class="eyebrow">今天</p>
        <h1>英语老师学习台</h1>
      </div>
      <el-button type="primary" :icon="Reading" @click="router.push('/study')">开始学习</el-button>
    </div>

    <el-alert v-if="learningStore.error" type="error" :title="learningStore.error" show-icon />

    <div class="stats-grid">
      <div class="stat">
        <span>规则总数</span>
        <strong>{{ dashboard?.total_rules ?? learningStore.totalRules }}</strong>
      </div>
      <div class="stat">
        <span>已接触</span>
        <strong>{{ dashboard?.learned_rules ?? 0 }}</strong>
      </div>
      <div class="stat">
        <span>已认证掌握</span>
        <strong>{{ dashboard?.mastered_rules ?? 0 }}</strong>
      </div>
      <div class="stat">
        <span>需要练习</span>
        <strong>{{ dashboard?.needs_practice ?? 0 }}</strong>
      </div>
      <div class="stat">
        <span>今日完成</span>
        <strong>{{ dashboard?.completed_today ?? 0 }}/{{ dashboard?.daily_goal ?? 10 }}</strong>
      </div>
      <div class="stat">
        <span>连续学习</span>
        <strong>{{ dashboard?.streak_days ?? 0 }} 天</strong>
      </div>
      <div class="stat">
        <span>跟读练习</span>
        <strong>{{ dashboard?.pronunciation?.recognized_attempts ?? 0 }}/{{ dashboard?.pronunciation?.total_attempts ?? 0 }}</strong>
      </div>
    </div>

    <section class="teacher-panel">
      <h2>老师指导</h2>
      <p>{{ dashboard?.recommendation || '从辅音和短元音开始：看字母组合、说出声音，再从左到右拼读。' }}</p>
      <p v-if="dashboard?.daily_plan">
        {{ dashboard.daily_plan.remaining === 0
          ? '今天的目标已完成，再做一次有把握的朗读巩固。'
          : `今天还需完成 ${dashboard.daily_plan.remaining} 题。${dashboard.daily_plan.focus}` }}
      </p>
    </section>

    <section class="unit-list">
      <h2>课程地图</h2>
      <div v-for="unit in learningStore.curriculum" :key="unit.slug" class="unit-row">
        <strong>{{ unit.title }}</strong>
        <span>{{ unit.rules.length }} 条规则</span>
      </div>
    </section>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Reading } from '@element-plus/icons-vue'
import { useLearningStore } from '@/stores/learning'
import { usePreferencesStore } from '@/stores/preferences'

const router = useRouter()
const learningStore = useLearningStore()
const preferences = usePreferencesStore()
const dashboard = computed(() => learningStore.dashboard)

onMounted(async () => {
  await learningStore.loadCurriculum()
  await learningStore.loadDashboard(preferences.dailyGoal)
})
</script>

<style scoped>
.page {
  display: grid;
  gap: 22px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: center;
}

.eyebrow {
  margin: 0;
  color: #0369a1;
  font-weight: 700;
}

h1,
h2 {
  margin: 0;
  color: #0f172a;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
}

.stat,
.teacher-panel,
.unit-list {
  border: 1px solid #dbe3ef;
  border-radius: 8px;
  background: #fff;
  padding: 18px;
}

.stat span {
  display: block;
  color: #64748b;
}

.stat strong {
  display: block;
  margin-top: 8px;
  font-size: 32px;
  color: #1d4ed8;
}

.teacher-panel p {
  margin: 10px 0 0;
  color: #475569;
}

.unit-list {
  display: grid;
  gap: 10px;
}

.unit-row {
  display: flex;
  justify-content: space-between;
  border-top: 1px solid #e2e8f0;
  padding-top: 10px;
  color: #334155;
}

@media (max-width: 900px) {
  .stats-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
</style>
