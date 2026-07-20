<template>
  <section class="page">
    <div class="page-header">
      <div>
        <p class="eyebrow">随时查规则</p>
        <h1>自然拼读规则库</h1>
      </div>
      <el-input v-model="query" maxlength="60" placeholder="输入单词或字母组合，例如 bright、cake、igh" clearable />
    </div>

    <p v-if="isSearching" class="search-status" aria-live="polite">正在查这个词的实际读音和字母块…</p>

    <section v-if="!query.trim()" class="method-band">
      <div>
        <p class="eyebrow">所有单词都用同一套方法</p>
        <h2>读写双向三步法</h2>
      </div>
      <div class="method-routes">
        <div><strong>读：看块 → 说音 → 连读</strong><span>先认字母块，每块只说当前词里的一个声音，再连续读出整词。</span></div>
        <div><strong>写：听词 → 拆音 → 写块</strong><span>先听完整单词，把声音拆开，再选择对应的字母或字母组合。</span></div>
      </div>
    </section>

    <section v-if="!query.trim()" class="view-switch">
      <div>
        <strong>选择查看方式</strong>
        <span>规则课用于按顺序学习；词族图用于比较和复习。</span>
      </div>
      <el-radio-group v-model="browseMode" size="large">
        <el-radio-button value="rules">按课程学习</el-radio-button>
        <el-radio-button value="spelling">按字母找声音</el-radio-button>
        <el-radio-button value="sound">按声音找拼写</el-radio-button>
      </el-radio-group>
    </section>

    <p v-if="!query.trim() && browseMode !== 'rules'" class="source-note">
      词族图吸收了新 PDF 的树状整理方法；音标、规则和例词以课程中已核验的规则为准。
    </p>

    <WordAnalysisPanel v-if="analysis" :analysis="analysis" :show-ipa="preferences.showIpa" />

    <section v-if="!query.trim() && browseMode === 'rules'" class="stage-picker">
      <el-tabs v-model="activeStage" stretch>
        <el-tab-pane v-for="stage in stageDefinitions" :key="stage.id" :label="stage.title" :name="stage.id" />
      </el-tabs>
      <div class="stage-intro">
        <strong>{{ currentStage.title }}</strong>
        <span>{{ currentStage.description }}</span>
      </div>
    </section>

    <section v-if="(!query.trim() && browseMode === 'rules') || (query.trim() && !isSearching && !isWholeWordQuery)" class="unit">
      <h2 v-if="query.trim()">搜索结果</h2>
      <div class="rule-grid">
        <PhonicsRuleCard
          v-for="rule in visibleRules"
          :key="rule.slug"
          :rule="rule"
          :show-ipa="preferences.showIpa"
        />
      </div>
    </section>

    <PhonicsFamilyExplorer
      v-else-if="!query.trim()"
      :mode="familyBrowseMode"
      :spelling-families="spellingFamilies"
      :sound-families="soundFamilies"
      :show-ipa="preferences.showIpa"
    />
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import PhonicsFamilyExplorer from '@/components/PhonicsFamilyExplorer.vue'
import PhonicsRuleCard from '@/components/PhonicsRuleCard.vue'
import WordAnalysisPanel from '@/components/WordAnalysisPanel.vue'
import { useLearningStore, type PhonicsRule } from '@/stores/learning'
import { usePreferencesStore } from '@/stores/preferences'
import {
  groupRulesBySound,
  groupRulesBySpelling,
  type SoundFamily,
  type SpellingFamily,
} from '@/utils/soundFamilies.mjs'

const learningStore = useLearningStore()
const preferences = usePreferencesStore()
const query = ref('')
const displayedTerm = ref('')
const isSearching = ref(false)
const analysis = computed(() => (
  !isSearching.value && displayedTerm.value === query.value.trim().toLowerCase()
    ? learningStore.wordAnalysis
    : null
))
const isWholeWordQuery = computed(() => Boolean(
  analysis.value && (
    analysis.value.matches.length > 1
    || analysis.value.unknown_parts.length
    || query.value.trim().length > 3
  )
))
const activeStage = ref('starter')
const browseMode = ref<'rules' | 'spelling' | 'sound'>('rules')
const familyBrowseMode = computed<'spelling' | 'sound'>(() => (
  browseMode.value === 'sound' ? 'sound' : 'spelling'
))

const starterRuleSlugs = [
  'consonants-2-s',
  'short-vowels-a',
  'consonants-1-t',
  'consonants-1-p',
  'short-vowels-i',
  'consonants-2-n',
  'consonants-2-m',
  'consonants-1-d',
]

interface StageDefinition {
  id: string
  title: string
  description: string
  unitSlugs: string[]
  ruleSlugs: string[]
  excludeRuleSlugs: string[]
}

const stageDefinitions: StageDefinition[] = [
  {
    id: 'starter',
    title: '1. 起步拼读',
    description: '先学一小组高频字母音，马上用它们从左到右拼读、反向拼写。',
    unitSlugs: [],
    ruleSlugs: starterRuleSlugs,
    excludeRuleSlugs: [],
  },
  {
    id: 'short-vowels',
    title: '2. 短元音扩展',
    description: '补齐其他常用辅音和短元音，每加一个新音都和已学内容混合练习。',
    unitSlugs: ['consonants-1', 'consonants-2', 'short-vowels'],
    ruleSlugs: [],
    excludeRuleSlugs: starterRuleSlugs,
  },
  {
    id: 'consonant-teams',
    title: '3. 辅音组合',
    description: '能稳定拼读简单词后，再学习 sh、ch、th、ng 等辅音组合。',
    unitSlugs: ['consonant-digraphs'],
    ruleSlugs: [],
    excludeRuleSlugs: [],
  },
  {
    id: 'long-vowels',
    title: '4. 长元音结构',
    description: '学习 a_e、i_e 等结构和常见长元音拼写，继续双向读写。',
    unitSlugs: ['split-digraphs', 'long-vowels-1'],
    ruleSlugs: [],
    excludeRuleSlugs: [],
  },
  {
    id: 'complex-vowels',
    title: '5. 复杂元音',
    description: '再比较元音组合、r 控制元音和同一声音的不同拼写。',
    unitSlugs: ['vowel-teams', 'long-vowels-4', 'r-controlled-vowels', 'alternate-vowels'],
    ruleSlugs: [],
    excludeRuleSlugs: [],
  },
  {
    id: 'endings',
    title: '6. 词尾与例外',
    description: '最后处理固定词尾、不发音字母和逐步加入的不规则高频词。',
    unitSlugs: ['silent-letters', 'word-endings', 'tricky-words'],
    ruleSlugs: [],
    excludeRuleSlugs: [],
  },
]

const currentStage = computed(() => stageDefinitions.find(stage => stage.id === activeStage.value) || stageDefinitions[0])
const allRules = computed<PhonicsRule[]>(() => learningStore.curriculum.flatMap(unit => unit.rules))
const soundFamilies = computed<SoundFamily[]>(() => groupRulesBySound(allRules.value))
const spellingFamilies = computed<SpellingFamily[]>(() => groupRulesBySpelling(allRules.value))
const visibleRules = computed<PhonicsRule[]>(() => {
  if (query.value.trim()) return learningStore.searchResults as PhonicsRule[]
  if (currentStage.value.ruleSlugs.length) {
    const order = new Map(currentStage.value.ruleSlugs.map((slug, index) => [slug, index]))
    return allRules.value
      .filter(rule => order.has(rule.slug))
      .sort((a, b) => (order.get(a.slug) ?? 0) - (order.get(b.slug) ?? 0))
  }
  const allowed = new Set(currentStage.value.unitSlugs)
  const excluded = new Set(currentStage.value.excludeRuleSlugs)
  return learningStore.curriculum.flatMap(unit => allowed.has(unit.slug)
    ? unit.rules.filter(rule => !excluded.has(rule.slug))
    : [])
})

let searchTimer: number | null = null
let searchSequence = 0

const search = async (term: string) => {
  const request = ++searchSequence
  isSearching.value = true
  const result = await learningStore.searchAndAnalyzeWord(term)
  if (request !== searchSequence || query.value.trim().toLowerCase() !== term) return
  displayedTerm.value = result.success ? term : ''
  isSearching.value = false
}

const clearSearch = () => {
  searchSequence += 1
  if (searchTimer !== null) window.clearTimeout(searchTimer)
  searchTimer = null
  isSearching.value = false
  displayedTerm.value = ''
  query.value = ''
  learningStore.clearSearchState()
}

watch(query, (value) => {
  const term = value.trim().toLowerCase()
  if (searchTimer !== null) window.clearTimeout(searchTimer)
  searchTimer = null
  if (!term) {
    clearSearch()
    return
  }
  isSearching.value = true
  searchTimer = window.setTimeout(() => {
    searchTimer = null
    void search(term)
  }, 300)
})

onMounted(async () => {
  await learningStore.loadCurriculum()
})

onUnmounted(() => {
  searchSequence += 1
  if (searchTimer !== null) window.clearTimeout(searchTimer)
})
</script>

<style scoped>
.page,
.unit {
  display: grid;
  gap: 18px;
}

.method-band {
  display: grid;
  grid-template-columns: minmax(180px, 0.35fr) minmax(0, 1fr);
  gap: 24px;
  border-block: 1px solid #cbd5e1;
  padding: 20px 0;
}

.method-routes {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}

.method-routes > div {
  display: grid;
  gap: 5px;
  border-left: 3px solid #2563eb;
  border-radius: 0 8px 8px 0;
  background: #eff6ff;
  padding: 10px 12px;
}

.method-routes > div:last-child {
  border-left-color: #be123c;
  background: #fff1f2;
}

.method-routes span,
.stage-intro span {
  color: #475569;
  line-height: 1.5;
}

.stage-picker {
  display: grid;
  gap: 8px;
}

.view-switch {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
}

.view-switch div:first-child {
  display: grid;
  gap: 4px;
}

.view-switch span,
.source-note {
  color: #64748b;
}

.search-status {
  margin: 0;
  border-left: 4px solid #0284c7;
  border-radius: 8px;
  background: #f0f9ff;
  padding: 10px 12px;
  color: #075985;
  font-weight: 750;
}

.source-note {
  margin: 0;
  border-left: 3px solid #0284c7;
  padding-left: 10px;
  line-height: 1.5;
}

.stage-intro {
  display: flex;
  align-items: baseline;
  gap: 12px;
  flex-wrap: wrap;
}

.page-header {
  display: grid;
  grid-template-columns: 1fr minmax(260px, 420px);
  gap: 16px;
  align-items: end;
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

.rule-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 12px;
}


@media (max-width: 760px) {
  .page-header {
    grid-template-columns: 1fr;
  }

  .method-band,
  .method-routes {
    grid-template-columns: 1fr;
  }

  .view-switch :deep(.el-radio-group) {
    width: 100%;
    display: grid;
    grid-template-columns: 1fr;
  }

  .view-switch :deep(.el-radio-button__inner) {
    width: 100%;
  }
}
</style>
