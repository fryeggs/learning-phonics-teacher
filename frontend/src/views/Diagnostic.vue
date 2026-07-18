<template>
  <section class="page">
    <header>
      <p class="eyebrow">学习诊断</p>
      <h1>先找出真正需要补的声音</h1>
      <p class="summary">独立完成读音选择和听音拼写，老师会据此安排后续练习。</p>
    </header>

    <el-alert v-if="learningStore.error" type="error" :title="learningStore.error" show-icon />

    <section class="diagnostic-panel">
      <div>
        <strong>本次诊断</strong>
        <p>先按英语接触程度选择起点，再用读音和拼写双向题核对。提示后答对仍不计入独立掌握。</p>
      </div>

      <fieldset class="stage-control">
        <legend>英语接触程度</legend>
        <el-radio-group v-model="learnerStage">
          <el-radio-button value="new">刚开始学</el-radio-button>
          <el-radio-button value="some">学过一些</el-radio-button>
          <el-radio-button value="confident">已经会读一些词</el-radio-button>
        </el-radio-group>
        <p>{{ stageDescription[learnerStage] }}</p>
      </fieldset>

      <div class="count-control" aria-label="诊断题数">
        <el-button :disabled="questionCount <= 6" @click="questionCount -= 2">减少</el-button>
        <span>{{ questionCount }} 题</span>
        <el-button :disabled="questionCount >= 20" @click="questionCount += 2">增加</el-button>
      </div>

      <el-button
        type="primary"
        size="large"
        :loading="learningStore.isLoading"
        @click="startDiagnostic"
      >
        开始诊断
      </el-button>
    </section>
  </section>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useLearningStore } from '@/stores/learning'

const router = useRouter()
const learningStore = useLearningStore()
const questionCount = ref(10)
const learnerStage = ref<'new' | 'some' | 'confident'>('new')
const stageDescription = {
  new: '从起步音和短词开始，逐步向上试。',
  some: '从常见短元音和辅音组合附近开始。',
  confident: '从长元音和复杂组合附近开始，再向两边核对。',
}

const startDiagnostic = async () => {
  const result = await learningStore.startStudySession('diagnostic', questionCount.value, {
    learner_stage: learnerStage.value,
    self_report: stageDescription[learnerStage.value],
  })
  if (result.success) {
    await router.push('/study')
  }
}
</script>

<style scoped>
.page {
  display: grid;
  gap: 20px;
  max-width: 760px;
}

.eyebrow {
  margin: 0;
  color: #0369a1;
  font-weight: 700;
}

h1 {
  margin: 4px 0 0;
  color: #0f172a;
}

.summary,
.diagnostic-panel p {
  color: #475569;
}

.stage-control {
  display: grid;
  gap: 10px;
  margin: 0;
  border: 0;
  padding: 0;
}

.stage-control legend {
  margin-bottom: 10px;
  color: #0f172a;
  font-weight: 800;
}

.stage-control :deep(.el-radio-group) {
  display: flex;
  flex-wrap: wrap;
}

.diagnostic-panel {
  display: grid;
  gap: 18px;
  padding: 20px;
  border: 1px solid #dbe3ef;
  border-radius: 8px;
  background: #fff;
}

.diagnostic-panel p {
  margin: 8px 0 0;
}

.count-control {
  display: flex;
  align-items: center;
  gap: 12px;
}

.count-control span {
  min-width: 64px;
  text-align: center;
  font-weight: 700;
}

@media (max-width: 640px) {
  .count-control {
    justify-content: space-between;
  }
}
</style>
