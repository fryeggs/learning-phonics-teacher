<template>
  <section class="page">
    <div class="page-header">
      <div>
        <p class="eyebrow">今天的小冒险</p>
        <h1>{{ dashboard?.today_mission?.title || '今天的 8 分钟任务' }}</h1>
        <p>重点音块：<b>{{ dashboard?.today_mission?.focus_grapheme || '从起步音开始' }}</b></p>
      </div>
      <el-button type="primary" size="large" :icon="Reading" @click="router.push('/study')">开始小课</el-button>
    </div>

    <div v-if="learningStore.error" class="load-error">
      <el-alert type="error" :title="learningStore.error" show-icon :closable="false" />
      <el-button :loading="learningStore.isLoading" @click="loadPage">重新加载</el-button>
    </div>

    <section class="mission-card">
      <div class="garden" aria-hidden="true">🌱</div>
      <div class="mission-content">
        <strong>{{ dashboard?.today_mission?.reward || '完成后为单词花园点亮一片叶子' }}</strong>
        <div class="mission-steps">
          <span v-for="(step, index) in dashboard?.today_mission?.steps || fallbackSteps" :key="step">
            <b>{{ index + 1 }}</b>{{ step }}
          </span>
        </div>
        <p v-if="dashboard?.daily_plan">
          {{ dashboard.daily_plan.summary || (dashboard.daily_plan.remaining === 0
            ? '今天的目标已经完成，可以轻松读一遍喜欢的故事。'
            : `还剩 ${dashboard.daily_plan.remaining} 个小步骤。${dashboard.daily_plan.focus}`) }}
        </p>
      </div>
    </section>

    <div class="gentle-stats">
      <article>
        <span>{{ dashboard?.foundation?.is_complete === false ? '起步音进度' : '今日完成' }}</span>
        <strong v-if="dashboard?.foundation?.is_complete === false">
          {{ dashboard.foundation.completed_count }}/{{ dashboard.foundation.total_count }}
        </strong>
        <strong v-else>{{ dashboard?.completed_today ?? 0 }}/{{ dashboard?.daily_goal ?? 10 }}</strong>
      </article>
      <article>
        <span>本周学习天数</span>
        <strong>{{ dashboard?.weekly_report?.learning_days ?? 0 }} 天</strong>
      </article>
      <article>
        <span>已认证规则</span>
        <strong>{{ dashboard?.mastered_rules ?? 0 }}</strong>
      </article>
      <article>
        <span>跟读练习（被听懂）</span>
        <strong>{{ dashboard?.pronunciation?.recognized_attempts ?? 0 }}/{{ dashboard?.pronunciation?.total_attempts ?? 0 }}</strong>
      </article>
    </div>

    <details class="parent-report" open>
      <summary>家长周报</summary>
      <div v-if="dashboard?.weekly_report" class="report-grid">
        <section>
          <h2>这周已经做到</h2>
          <ul><li v-for="item in dashboard.weekly_report.can_do" :key="item">{{ item }}</li></ul>
          <p>{{ dashboard.weekly_report.needs_help }}</p>
        </section>
        <section class="home-action">
          <h2>今天在家做什么</h2>
          <p>{{ dashboard.weekly_report.home_activity }}</p>
        </section>
        <dl>
          <div><dt>练习次数</dt><dd>{{ dashboard.weekly_report.attempts }}</dd></div>
          <div><dt>独立迁移词</dt><dd>{{ dashboard.weekly_report.independent_words }}</dd></div>
          <div><dt>本周正确率</dt><dd>{{ dashboard.weekly_report.accuracy_rate }}%</dd></div>
        </dl>
      </div>
    </details>

    <details class="course-details">
      <summary>查看完整课程与学习数据</summary>
      <p><b>老师指导：</b>{{ dashboard?.recommendation }}</p>
      <p class="quiet-note">系统保留 {{ dashboard?.streak_days ?? 0 }} 天的连续记录，仅用于回顾，不会因中断而惩罚孩子。</p>
      <div class="unit-list">
        <div v-for="unit in learningStore.curriculum" :key="unit.slug" class="unit-row">
          <strong>{{ unit.title }}</strong><span>{{ unit.rules.length }} 条规则</span>
        </div>
      </div>
      <small>已接触 {{ dashboard?.learned_rules ?? 0 }}/{{ dashboard?.total_rules ?? learningStore.totalRules }}；需要练习 {{ dashboard?.needs_practice ?? 0 }}。</small>
    </details>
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
const fallbackSteps = ['复习 2 个旧音', '拼读和拼写', '读一则微故事', '说出故事意思']

const loadPage = async () => {
  learningStore.clearError()
  await Promise.all([
    learningStore.loadCurriculum(),
    learningStore.loadDashboard(preferences.dailyGoal),
  ])
}

onMounted(loadPage)
</script>

<style scoped>
.page { display: grid; gap: 20px; }
.page-header { display: flex; justify-content: space-between; align-items: center; gap: 16px; }
.page-header p { margin: 6px 0 0; color: #475569; }
.eyebrow { margin: 0 !important; color: #15803d !important; font-weight: 800; }
h1, h2 { margin: 0; color: #0f172a; }
.mission-card { display: flex; gap: 20px; align-items: center; border: 1px solid #86efac; border-radius: 22px; background: linear-gradient(135deg, #f0fdf4, #eff6ff); padding: clamp(18px, 4vw, 30px); }
.garden { font-size: clamp(58px, 10vw, 92px); }
.mission-content { display: grid; flex: 1; gap: 14px; }
.mission-content > strong { color: #166534; font-size: 18px; }
.mission-content p { margin: 0; color: #475569; }
.mission-steps { display: grid; grid-template-columns: repeat(auto-fit, minmax(132px, 1fr)); gap: 10px; }
.mission-steps span { display: grid; gap: 6px; border-radius: 14px; background: #fff; color: #334155; padding: 12px; font-weight: 750; }
.mission-steps b { width: 24px; height: 24px; display: grid; place-items: center; border-radius: 50%; background: #2563eb; color: #fff; }
.gentle-stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }
.gentle-stats article { border: 1px solid #dbe3ef; border-radius: 16px; background: #fff; padding: 16px; }
.gentle-stats span { color: #64748b; }
.gentle-stats strong { display: block; margin-top: 7px; color: #1d4ed8; font-size: 26px; }
.parent-report, .course-details { border: 1px solid #dbe3ef; border-radius: 16px; background: #fff; padding: 16px 18px; }
summary { color: #0f172a; cursor: pointer; font-size: 18px; font-weight: 850; }
.report-grid { display: grid; grid-template-columns: 1.2fr 1fr; gap: 16px; margin-top: 16px; }
.report-grid section { display: grid; gap: 9px; border-radius: 14px; background: #f8fafc; padding: 15px; }
.report-grid h2 { font-size: 18px; }
.report-grid p, .report-grid li { color: #475569; }
.report-grid ul { margin: 0; padding-left: 20px; }
.home-action { background: #fffbeb !important; }
.report-grid dl { grid-column: 1 / -1; display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin: 0; }
.report-grid dl div { border-radius: 12px; background: #eff6ff; padding: 12px; }
dt { color: #64748b; } dd { margin: 5px 0 0; color: #1d4ed8; font-size: 22px; font-weight: 850; }
.course-details > p, .course-details > small { color: #475569; }
.quiet-note { font-size: 13px; }
.unit-list { display: grid; gap: 8px; margin: 12px 0; }
.unit-row { display: flex; justify-content: space-between; border-top: 1px solid #e2e8f0; padding-top: 8px; color: #334155; }
@media (max-width: 900px) { .mission-steps, .gentle-stats { grid-template-columns: repeat(2, 1fr); } .report-grid { grid-template-columns: 1fr; } }
@media (max-width: 560px) { .page-header, .mission-card { align-items: flex-start; flex-direction: column; } .garden { display: none; } .report-grid dl { grid-template-columns: 1fr; } }
</style>
