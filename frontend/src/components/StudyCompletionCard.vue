<template>
  <section class="completion-card">
    <div class="reward-leaf">🌿</div>
    <div>
      <p class="eyebrow">单词花园长出一片新叶子</p>
      <h2>今天的小课完成了</h2>
      <p>
        完成 {{ summary.total_items }} 个学习步骤；
        独立作答正确率 {{ summary.independent_accuracy_rate }}%
        （{{ summary.independent_correct_answers }}/{{ summary.independent_items }}）。
      </p>
      <div v-if="summary.repair_attempted" class="repair-summary" aria-live="polite">
        <strong>错题回访</strong>
        <span v-if="summary.repaired_errors" class="repair-passed">
          撤掉提示、换一个词后，独立答对 {{ summary.repaired_errors }} 个声音规则。
        </span>
        <span v-if="summary.unresolved_errors" class="repair-pending">
          还有 {{ summary.unresolved_errors }} 个没有独立通过，已放进下次优先复习。
        </span>
      </div>
      <p>同词引导重做只算练习，不会冒充独立掌握。</p>
    </div>
    <el-button type="primary" @click="$emit('restart')">再学一小课</el-button>
  </section>
</template>

<script setup lang="ts">
import type { CompletionSummary } from '@/types/phonics'

defineProps<{ summary: CompletionSummary }>()
defineEmits<{ restart: [] }>()
</script>

<style scoped>
.completion-card { display: flex; align-items: center; gap: 18px; border: 1px solid #dbe3ef; border-radius: 18px; background: #fff; padding: clamp(16px, 3vw, 24px); }
.completion-card > div:nth-child(2) { display: grid; flex: 1; gap: 7px; }
.completion-card p { margin: 0; color: #475569; }
.eyebrow { margin: 0; color: #0369a1; font-weight: 800; }
h2 { margin: 0; color: #0f172a; }
.repair-summary { display: grid; gap: 5px; border-radius: 12px; background: #f8fafc; padding: 11px 13px; }
.repair-summary strong { color: #0f172a; }
.repair-passed { color: #166534; font-weight: 750; }
.repair-pending { color: #9a3412; font-weight: 750; }
.reward-leaf { font-size: 54px; }
@media (max-width: 560px) { .completion-card { align-items: flex-start; flex-direction: column; } }
</style>
