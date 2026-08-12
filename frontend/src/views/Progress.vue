<template>
  <section class="page">
    <div>
      <p class="eyebrow">多轮认证</p>
      <h1>自然拼读学习进度</h1>
    </div>

    <div v-if="learningStore.error" class="load-error">
      <el-alert type="error" :title="learningStore.error" show-icon :closable="false" />
      <el-button :loading="learningStore.isLoading" @click="loadPage">重新加载</el-button>
    </div>

    <section v-if="learningStore.learningPath?.teacher_plan" class="teacher-plan">
      <strong>老师下一步安排</strong>
      <p>{{ learningStore.learningPath.teacher_plan.next_action }}</p>
    </section>

    <article v-for="unit in learningStore.learningPath?.units || []" :key="unit.slug" class="unit-row" :class="unit.state">
      <div>
        <strong>{{ unit.title }}</strong>
        <p>{{ unit.secure_rules }}/{{ unit.total_rules }} 条规则通过认证 · 完成度 {{ unit.readiness_percent }}%</p>
      </div>
      <div class="mastery">
        <span>{{ stateLabel[unit.state] || unit.state }}</span>
      </div>
    </article>
  </section>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import { useLearningStore } from '@/stores/learning'

const learningStore = useLearningStore()
const stateLabel: Record<string, string> = { secure: '已认证', current: '正在学习', locked: '尚未解锁' }

const loadPage = async () => {
  learningStore.clearError()
  await Promise.all([learningStore.loadProgress(), learningStore.loadLearningPath()])
}

onMounted(loadPage)
</script>

<style scoped>
.page {
  display: grid;
  gap: 14px;
}

.eyebrow {
  margin: 0;
  color: #0369a1;
  font-weight: 700;
}

h1 {
  margin: 0;
  color: #0f172a;
}

.unit-row,
.teacher-plan {
  border: 1px solid #dbe3ef;
  border-radius: 8px;
  background: #fff;
  padding: 16px;
  display: flex;
  justify-content: space-between;
  gap: 16px;
}

.unit-row.locked {
  opacity: 0.58;
}

.unit-row.current {
  border-color: #38bdf8;
}

.teacher-plan p {
  margin: 8px 0 0;
  color: #475569;
}

.unit-row p {
  margin: 6px 0 0;
  color: #64748b;
}

.mastery {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  align-items: center;
  color: #0369a1;
  font-weight: 700;
}
</style>
