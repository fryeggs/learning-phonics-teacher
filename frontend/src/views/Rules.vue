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

    <section v-if="analysis" class="analysis-panel">
      <div class="analysis-header">
        <div>
          <p class="eyebrow">单词拆解</p>
          <ColorCodedWord
            :word="analysis.word"
            :segments="analysisSegments"
            size="heading"
            show-legend
          />
          <AudioPlayer :text="analysis.word" title="播放单词发音" />
          <div class="whole-hint">
            <b>整词中文近似</b>
            <strong v-if="analysis.pronunciation_hint">{{ analysis.pronunciation_hint }}</strong>
            <span v-else>看右侧每个字母块的中文提示</span>
            <small>{{ analysis.approximation_note }}</small>
          </div>
          <p class="analysis-meta">
            规则覆盖 {{ analysis.coverage_percent }}% · {{ confidenceLabel[analysis.confidence] }} · {{ sourceLabel[analysis.analysis_source] }}
          </p>
        </div>
        <div class="match-row">
          <span
            v-for="match in analysis.matches"
            :key="`${match.start}-${match.end}-${match.grapheme}`"
            class="analysis-match"
            :class="match.role"
          >
            <span class="match-code"><strong>{{ match.text }}</strong><em>{{ match.role_label }}</em></span>
            <b>{{ match.sound_hint }}</b>
            <small class="ipa-token" :class="{ subdued: !preferences.showIpa }">本词国际音标：{{ match.phoneme }}</small>
          </span>
        </div>
      </div>
      <div class="analysis-columns">
        <div class="routine-card reading">
          <h3>读：看块 → 说音 → 连读</h3>
          <ol>
            <li v-for="step in analysis.teacher_steps" :key="step">{{ step }}</li>
          </ol>
          <p class="blend-line">分块拼读：{{ analysis.blend_text }}</p>
          <p v-if="analysis.word_ipa" class="blend-line ipa-token" :class="{ subdued: !preferences.showIpa }">整词国际音标：{{ analysis.word_ipa }}</p>
          <p v-else class="blend-line">整词音标暂不能可靠生成，请先听标准发音。</p>
        </div>
        <div class="routine-card spelling">
          <h3>写：听词 → 拆音 → 写块</h3>
          <ol>
            <li v-for="step in analysis.spelling_steps" :key="step">{{ step }}</li>
          </ol>
        </div>
      </div>
      <p class="syllable-cue"><b>{{ analysis.syllable_count_hint }} 个音节</b><span>{{ analysis.syllable_steps[0] }}</span></p>
      <p v-if="analysis.unknown_parts.length" class="unknown">暂时不能确定：{{ analysis.unknown_parts.map(part => part.text).join('、') }}</p>
      <p v-if="analysis.is_tricky" class="unknown">这是不规则高频词，需要按“心形词”步骤整体记忆。</p>
      <PronunciationPractice
        :key="analysis.word"
        :word="analysis.word"
        :phoneme="analysis.word_ipa || ''"
        :sound-hint="analysis.pronunciation_hint || analysis.matches[0]?.sound_hint"
        title="开麦跟读这个词"
        compact
      />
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

    <section v-if="(!query.trim() && browseMode === 'rules') || (query.trim() && !isSearching && !isWholeWordQuery)" class="unit">
      <h2 v-if="query.trim()">搜索结果</h2>
      <div class="rule-grid">
        <article v-for="rule in visibleRules" :key="rule.slug" class="rule-card">
          <div class="rule-head">
            <strong>{{ rule.grapheme }}</strong>
            <span class="ipa-token" :class="{ subdued: !preferences.showIpa }"><small>国际音标</small>{{ rule.phoneme }}</span>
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
          <div class="approximation-block">
            <b>中文近似提示</b>
            <p>{{ rule.sound_hint }}</p>
            <small>先听音频再模仿；辅音不要在后面加“呃”。</small>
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
          <details v-if="rule.words[0]" class="practice-details">
            <summary>开麦跟读代表词</summary>
            <PronunciationPractice
              :word="rule.words[0].word"
              :phoneme="rule.words[0].word_ipa"
              :sound-hint="rule.sound_hint"
              title="听清后开麦跟读"
              compact
            />
          </details>
          <el-collapse>
            <el-collapse-item title="展开规则细节">
              <p>{{ rule.rule_summary }}</p>
              <p>{{ rule.teacher_tip }}</p>
            </el-collapse-item>
          </el-collapse>
        </article>
      </div>
    </section>

    <section v-else-if="!query.trim() && browseMode === 'spelling'" class="family-section">
      <div class="family-heading">
        <h2>按字母找声音</h2>
        <p>先找到字母或字母组合，再比较它在不同单词中可能代表的声音。</p>
      </div>
      <div class="family-grid">
        <article v-for="family in spellingFamilies" :key="family.grapheme" class="family-card">
          <strong class="family-symbol">{{ family.grapheme }}</strong>
          <div class="sound-list">
            <div v-for="sound in family.sounds" :key="sound.phoneme" class="sound-chip">
              <span class="ipa-token" :class="{ subdued: !preferences.showIpa }">{{ sound.phoneme }}</span>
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

    <section v-else-if="!query.trim()" class="family-section">
      <div class="family-heading">
        <h2>按声音找拼写</h2>
        <p>先听清一个声音，再比较英语中哪些字母或组合可以写出这个音。</p>
      </div>
      <div class="family-grid">
        <article v-for="family in soundFamilies" :key="family.phoneme" class="family-card">
          <div class="family-sound">
            <strong class="family-symbol ipa-token" :class="{ subdued: !preferences.showIpa }">{{ family.phoneme }}</strong>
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
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import AudioPlayer from '@/components/AudioPlayer.vue'
import ColorCodedWord from '@/components/ColorCodedWord.vue'
import PhonemeAudio from '@/components/PhonemeAudio.vue'
import PronunciationPractice from '@/components/PronunciationPractice.vue'
import { useLearningStore, type PhonicsRule } from '@/stores/learning'
import { usePreferencesStore } from '@/stores/preferences'
import {
  groupRulesBySound,
  groupRulesBySpelling,
  type SoundFamily,
  type SpellingFamily,
} from '@/utils/soundFamilies.mjs'
import { buildAnalysisWordSegments } from '@/utils/wordSegments.mjs'

const learningStore = useLearningStore()
const preferences = usePreferencesStore()
const confidenceLabel: Record<string, string> = { high: '规则匹配度高', review: '存在不确定性，需要核对', tricky: '含不规则部分' }
const sourceLabel: Record<string, string> = {
  'curated-course-word': '课程校订切分',
  'rule-heuristic': '规则推测，需核对词典',
}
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
const analysisSegments = computed(() => analysis.value
  ? buildAnalysisWordSegments(analysis.value.word, analysis.value.matches, analysis.value.unknown_parts)
  : [])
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

let searchTimer: number | null = null
let searchSequence = 0

const search = async (term: string) => {
  const request = ++searchSequence
  isSearching.value = true
  await Promise.all([
    learningStore.searchRules(term),
    learningStore.analyzeWord(term)
  ])
  if (request !== searchSequence || query.value.trim().toLowerCase() !== term) return
  displayedTerm.value = term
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

.ipa-token { color: #6d28d9; font-weight: 800; }
.ipa-token.subdued { color: #64748b; font-weight: 650; }
.rule-head .ipa-token { display: grid; gap: 2px; }
.rule-head .ipa-token small { color: #64748b; font-size: 11px; }
.practice-details summary { color: #1d4ed8; cursor: pointer; font-weight: 800; }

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
  grid-template-columns: minmax(240px, 0.42fr) minmax(0, 1fr);
  gap: 22px;
  align-items: start;
}

.analysis-meta {
  margin: 6px 0 0;
  color: #64748b;
  font-weight: 700;
}

.match-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 10px;
}

.match-row > .analysis-match {
  display: grid;
  align-content: start;
  gap: 7px;
  min-height: 124px;
  border: 2px solid #60a5fa;
  border-radius: 12px;
  background: #dbeafe;
  color: #1d4ed8;
  padding: 11px 12px;
}

.match-code {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
}

.match-code strong { font-size: 28px; }
.match-code em {
  border-radius: 999px;
  background: rgb(255 255 255 / 75%);
  padding: 2px 7px;
  font-size: 12px;
  font-style: normal;
  font-weight: 800;
}

.analysis-match > b { color: #0f172a; font-size: 14px; line-height: 1.48; }
.analysis-match > small { color: currentColor; opacity: 0.82; }
.match-row > .analysis-match.vowel { color: #b91c1c; background: #fee2e2; border-color: #ef4444; }
.match-row > .analysis-match.vowel-team { color: #be123c; background: #ffe4e6; border-color: #f43f5e; border-style: double; }
.match-row > .analysis-match.consonant { color: #1d4ed8; background: #dbeafe; border-color: #3b82f6; }
.match-row > .analysis-match.consonant-team { color: #4338ca; background: #e0e7ff; border-color: #6366f1; border-style: double; }
.match-row > .analysis-match.ending { color: #7e22ce; background: #f3e8ff; border-color: #a855f7; border-style: dashed; }
.match-row > .analysis-match.silent { color: #475569; background: #e2e8f0; border-color: #64748b; border-style: dotted; }
.match-row > .analysis-match.irregular { color: #b45309; background: #fef3c7; border-color: #f59e0b; }

.whole-hint {
  display: grid;
  gap: 3px;
  margin-top: 10px;
  border-left: 4px solid #f59e0b;
  border-radius: 0 8px 8px 0;
  background: #fffbeb;
  padding: 9px 11px;
}

.whole-hint strong { color: #92400e; font-size: 22px; }
.whole-hint span { color: #334155; font-weight: 700; }
.whole-hint small { color: #64748b; line-height: 1.4; }

.analysis-columns {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
}

.routine-card {
  border: 1px solid #bfdbfe;
  border-radius: 10px;
  background: #f8fbff;
  padding: 14px 16px;
}

.routine-card.spelling {
  border-color: #fecdd3;
  background: #fffafb;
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

.blend-line {
  margin: 10px 0 0;
  border-radius: 7px;
  background: #dbeafe;
  color: #1e3a8a;
  padding: 8px 10px;
  font-weight: 850;
}

.syllable-cue {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
  margin: 0;
  border-top: 1px solid #e2e8f0;
  padding-top: 12px;
  color: #475569;
}

.syllable-cue b {
  border-radius: 999px;
  background: #f1f5f9;
  color: #0f172a;
  padding: 4px 9px;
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

.approximation-block {
  border: 1px solid #fde68a;
  border-radius: 8px;
  background: #fffbeb;
  padding: 9px 10px;
}

.approximation-block p {
  margin: 4px 0;
  color: #0f172a;
  line-height: 1.5;
  font-weight: 700;
}

.approximation-block small { color: #78716c; line-height: 1.4; }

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
