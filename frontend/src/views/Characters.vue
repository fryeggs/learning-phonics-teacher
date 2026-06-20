<template>
  <section class="page">
    <div class="page-header">
      <div>
        <p class="eyebrow">随时查规则</p>
        <h1>自然拼读规则库</h1>
      </div>
      <el-input v-model="query" placeholder="输入单词或字母组合，例如 bright、cake、igh" clearable @input="search" @clear="clearSearch" />
    </div>

    <section v-if="!query.trim()" class="method-band">
      <div>
        <p class="eyebrow">所有单词都用同一套方法</p>
        <h2>四步读词法</h2>
      </div>
      <ol>
        <li><strong>找组合</strong><span>先圈出两个或多个字母组成的发音单位。</span></li>
        <li><strong>逐个发音</strong><span>每个字母或组合只说一个声音。</span></li>
        <li><strong>连起来读</strong><span>从左到右，把声音越连越快。</span></li>
        <li><strong>例外单记</strong><span>不规则部分标出来，整词听、读、写。</span></li>
      </ol>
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

    <section v-if="analysis" class="analysis-panel">
      <div class="analysis-header">
        <div>
          <p class="eyebrow">单词拆解</p>
          <h2>{{ analysis.word }}</h2>
          <AudioPlayer :text="analysis.word" title="播放单词发音" />
          <p class="analysis-meta">规则覆盖 {{ analysis.coverage_percent }}% · {{ confidenceLabel[analysis.confidence] }}</p>
        </div>
        <div class="match-row">
          <span v-for="match in analysis.matches" :key="`${match.start}-${match.end}-${match.grapheme}`">
            {{ match.text }} <strong>{{ match.grapheme }}</strong> {{ match.possible_phonemes.join(' / ') }}
          </span>
        </div>
      </div>
      <div class="analysis-columns">
        <div>
          <h3>怎么读</h3>
          <ol>
            <li v-for="step in analysis.teacher_steps" :key="step">{{ step }}</li>
          </ol>
        </div>
        <div>
          <h3>怎么写</h3>
          <ol>
            <li v-for="step in analysis.spelling_steps" :key="step">{{ step }}</li>
          </ol>
        </div>
        <div>
          <h3>音节提示 · 约 {{ analysis.syllable_count_hint }} 个</h3>
          <ol>
            <li v-for="step in analysis.syllable_steps" :key="step">{{ step }}</li>
          </ol>
        </div>
      </div>
      <p v-if="analysis.unknown_parts.length" class="unknown">暂时不能确定：{{ analysis.unknown_parts.map(part => part.text).join('、') }}</p>
      <p v-if="analysis.is_tricky" class="unknown">这是不规则高频词，需要按“心形词”步骤整体记忆。</p>
    </section>

    <section v-if="!query.trim() && browseMode === 'rules'" class="stage-picker">
      <el-tabs v-model="activeStage" stretch>
        <el-tab-pane v-for="stage in stageDefinitions" :key="stage.id" :label="stage.title" :name="stage.id" />
      </el-tabs>
      <div class="stage-intro">
        <strong>{{ currentStage.title }}</strong>
        <span>{{ currentStage.description }}</span>
      </div>
    </section>

    <section v-if="query.trim() || browseMode === 'rules'" class="unit">
      <h2 v-if="query.trim()">搜索结果</h2>
      <div class="rule-grid">
        <article v-for="rule in visibleRules" :key="rule.slug" class="rule-card">
          <div class="rule-head">
            <strong>{{ rule.grapheme }}</strong>
            <span v-if="preferences.showIpa">{{ rule.phoneme }}</span>
          </div>
          <small class="technical-label">{{ rule.unit_title }}</small>
          <div class="sound-action">
            <PhonemeAudio
              v-if="rule.sound_audio_urls.length"
              :srcs="rule.sound_audio_urls"
              :label="rule.sound_playback_kind === 'human-sequence' ? '听组合音' : '听这个音'"
              :title="`播放 ${rule.phoneme} 的真人示范`"
            />
            <AudioPlayer
              v-else-if="rule.words[0]"
              :text="rule.words[0].word"
              :label="rule.sound_playback_kind === 'whole-word' ? '听整词' : '听代表词'"
              :title="`播放 ${rule.words[0].word}，在单词中确认这个发音`"
            />
          </div>
          <div class="memory-block">
            <b>一句话记住</b>
            <p>{{ rule.memory_tip }}</p>
          </div>
          <div v-if="rule.words[0]" class="anchor-word">
            <b>代表词</b>
            <span><strong>{{ rule.words[0].word }}</strong> · {{ rule.words[0].meaning }}</span>
            <AudioPlayer :text="rule.words[0].word" title="播放代表词" />
          </div>
          <p class="imitate">跟着读 3 次：听一次，模仿一次，声音要短而清楚。</p>
          <el-collapse>
            <el-collapse-item title="展开规则细节">
              <p>{{ rule.rule_summary }}</p>
              <p>{{ rule.teacher_tip }}</p>
            </el-collapse-item>
          </el-collapse>
        </article>
      </div>
    </section>

    <section v-else-if="browseMode === 'spelling'" class="family-section">
      <div class="family-heading">
        <h2>按字母找声音</h2>
        <p>先找到字母或字母组合，再比较它在不同单词中可能代表的声音。</p>
      </div>
      <div class="family-grid">
        <article v-for="family in spellingFamilies" :key="family.grapheme" class="family-card">
          <strong class="family-symbol">{{ family.grapheme }}</strong>
          <div class="sound-list">
            <div v-for="sound in family.sounds" :key="sound.phoneme" class="sound-chip">
              <span v-if="preferences.showIpa">{{ sound.phoneme }}</span>
              <PhonemeAudio
                v-if="sound.audioUrls.length"
                :srcs="sound.audioUrls"
                :label="sound.playbackKind === 'human-sequence' ? '听组合音' : '听这个音'"
              />
              <AudioPlayer v-else :text="sound.anchorWord" label="听代表词" />
            </div>
          </div>
          <ul>
            <li v-for="example in family.examples" :key="example.word">
              <b>{{ example.word }}</b><span>{{ example.meaning }}</span>
              <AudioPlayer :text="example.word" :title="`播放 ${example.word}`" />
            </li>
          </ul>
        </article>
      </div>
    </section>

    <section v-else class="family-section">
      <div class="family-heading">
        <h2>按声音找拼写</h2>
        <p>先听清一个声音，再比较英语中哪些字母或组合可以写出这个音。</p>
      </div>
      <div class="family-grid">
        <article v-for="family in soundFamilies" :key="family.phoneme" class="family-card">
          <div class="family-sound">
            <strong v-if="preferences.showIpa" class="family-symbol">{{ family.phoneme }}</strong>
            <PhonemeAudio
              v-if="family.soundAudioUrls.length"
              :srcs="family.soundAudioUrls"
              :label="family.playbackKind === 'human-sequence' ? '听组合音' : '听这个音'"
              :title="`播放 ${family.phoneme} 的真人示范`"
            />
            <AudioPlayer v-else :text="family.anchorWord" label="听代表词" title="播放代表词确认发音" />
          </div>
          <div class="chip-row spelling-chips">
            <span v-for="grapheme in family.graphemes" :key="grapheme">{{ grapheme }}</span>
          </div>
          <ul>
            <li v-for="example in family.examples" :key="example.word">
              <b>{{ example.word }}</b><span>{{ example.meaning }}</span>
              <AudioPlayer :text="example.word" :title="`播放 ${example.word}`" />
            </li>
          </ul>
        </article>
      </div>
    </section>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import AudioPlayer from '@/components/AudioPlayer.vue'
import PhonemeAudio from '@/components/PhonemeAudio.vue'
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
const confidenceLabel: Record<string, string> = { high: '规则匹配度高', review: '存在多种可能，需要核对', tricky: '含不规则部分' }
const query = ref('')
const analysis = computed(() => learningStore.wordAnalysis)
const activeStage = ref('starter')
const browseMode = ref<'rules' | 'spelling' | 'sound'>('rules')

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

const search = async () => {
  const term = query.value.trim()
  if (term) {
    await Promise.all([
      learningStore.searchRules(term),
      learningStore.analyzeWord(term)
    ])
  } else {
    clearSearch()
  }
}

const clearSearch = () => {
  query.value = ''
  learningStore.searchResults = []
  learningStore.clearWordAnalysis()
}

onMounted(async () => {
  await learningStore.loadCurriculum()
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

.method-band ol {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
  margin: 0;
  padding: 0;
  list-style: none;
  counter-reset: method;
}

.method-band li {
  display: grid;
  gap: 5px;
  border-left: 3px solid #2563eb;
  padding-left: 10px;
}

.method-band li span,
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

.view-switch div:first-child,
.family-heading {
  display: grid;
  gap: 4px;
}

.view-switch span,
.family-heading p,
.source-note {
  color: #64748b;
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

.family-section {
  display: grid;
  gap: 16px;
}

.family-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(270px, 1fr));
  gap: 12px;
}

.family-card {
  display: grid;
  align-content: start;
  gap: 12px;
  border: 1px solid #dbe3ef;
  border-radius: 8px;
  background: #fff;
  padding: 16px;
}

.family-symbol {
  color: #1d4ed8;
  font-size: 28px;
}

.family-sound {
  min-height: 38px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.family-sound small {
  color: #92400e;
}

.chip-row {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
}

.sound-list {
  display: grid;
  gap: 8px;
}

.sound-chip {
  min-height: 36px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  border: 1px solid #bfdbfe;
  border-radius: 6px;
  background: #eff6ff;
  padding: 4px 6px 4px 10px;
}

.sound-chip > span {
  color: #1e3a8a;
  font-weight: 700;
}

.chip-row span {
  border: 1px solid #bfdbfe;
  border-radius: 6px;
  background: #eff6ff;
  color: #1e3a8a;
  padding: 5px 8px;
  font-weight: 700;
}

.spelling-chips span {
  font-size: 18px;
}

.family-card ul {
  display: grid;
  gap: 8px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.family-card li {
  min-height: 34px;
  display: grid;
  grid-template-columns: minmax(70px, auto) 1fr auto;
  align-items: center;
  gap: 8px;
  border-top: 1px solid #eef2f7;
  padding-top: 8px;
}

.family-card li b {
  color: #0f172a;
}

.family-card li span {
  color: #475569;
}

.analysis-panel {
  display: grid;
  gap: 16px;
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  background: #fff;
  padding: 18px;
}

.analysis-header {
  display: grid;
  grid-template-columns: minmax(140px, 220px) 1fr;
  gap: 16px;
  align-items: start;
}

.analysis-header h2 {
  font-size: 34px;
}

.analysis-meta {
  margin: 6px 0 0;
  color: #64748b;
  font-weight: 700;
}

.match-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.match-row span {
  border: 1px solid #bfdbfe;
  border-radius: 8px;
  background: #eff6ff;
  color: #1e3a8a;
  padding: 8px 10px;
}

.analysis-columns {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
}

.analysis-columns h3 {
  margin: 0 0 8px;
  color: #0f172a;
}

.analysis-columns ol {
  margin: 0;
  padding-left: 20px;
  color: #334155;
}

.analysis-columns li + li {
  margin-top: 6px;
}

.unknown {
  margin: 0;
  color: #b45309;
  font-weight: 700;
}

.rule-card {
  border: 1px solid #dbe3ef;
  border-radius: 8px;
  background: #fff;
  padding: 16px;
  display: grid;
  gap: 12px;
}

.rule-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
}

.rule-head strong {
  font-size: 32px;
  color: #1d4ed8;
}

.rule-head span {
  color: #0369a1;
  font-weight: 700;
}

.memory-block p,
.imitate,
.rule-card :deep(.el-collapse-item__content) p {
  color: #475569;
  margin: 5px 0 0;
  line-height: 1.55;
}

.technical-label {
  color: #64748b;
}

.sound-action small {
  color: #92400e;
  line-height: 1.45;
}

.memory-block {
  border-left: 3px solid #dc2626;
  padding-left: 10px;
}

.anchor-word {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  background: #f1f5f9;
  border-radius: 8px;
  padding: 9px 10px;
}

.anchor-word strong {
  font-size: 19px;
  color: #1d4ed8;
}

.imitate {
  font-weight: 700;
}

.rule-card :deep(.el-collapse) {
  border: 0;
}

@media (max-width: 760px) {
  .page-header {
    grid-template-columns: 1fr;
  }

  .analysis-header,
  .analysis-columns {
    grid-template-columns: 1fr;
  }

  .method-band,
  .method-band ol {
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
