<template>
  <section class="analysis-panel">
    <div class="analysis-header">
      <div>
        <p class="eyebrow">单词拆解</p>
        <ColorCodedWord
          :word="props.analysis.word"
          :segments="analysisSegments"
          size="heading"
          show-legend
        />
        <AudioPlayer :text="props.analysis.word" title="播放单词发音" />
        <div class="whole-hint">
          <b>整词中文近似</b>
          <strong v-if="props.analysis.pronunciation_hint">{{ props.analysis.pronunciation_hint }}</strong>
          <span v-else>看右侧每个字母块的中文提示</span>
          <small>{{ props.analysis.approximation_note }}</small>
        </div>
        <p class="analysis-meta">
          规则覆盖 {{ props.analysis.coverage_percent }}% · {{ confidenceLabel[props.analysis.confidence] }} · {{ sourceLabel[props.analysis.analysis_source] }}
        </p>
      </div>
      <div class="match-row">
        <span
          v-for="match in props.analysis.matches"
          :key="`${match.start}-${match.end}-${match.grapheme}`"
          class="analysis-match"
          :class="match.role"
        >
          <span class="match-code"><strong>{{ match.text }}</strong><em>{{ match.role_label }}</em></span>
          <b>{{ match.sound_hint }}</b>
          <small class="ipa-token" :class="{ subdued: !props.showIpa }">本词国际音标：{{ match.phoneme }}</small>
        </span>
      </div>
    </div>
    <div class="analysis-columns">
      <div class="routine-card reading">
        <h3>读：看块 → 说音 → 连读</h3>
        <ol>
          <li v-for="step in props.analysis.teacher_steps" :key="step">{{ step }}</li>
        </ol>
        <p class="blend-line">分块拼读：{{ props.analysis.blend_text }}</p>
        <p v-if="props.analysis.word_ipa" class="blend-line ipa-token" :class="{ subdued: !props.showIpa }">整词国际音标：{{ props.analysis.word_ipa }}</p>
        <p v-else class="blend-line">整词音标暂不能可靠生成，请先听标准发音。</p>
      </div>
      <div class="routine-card spelling">
        <h3>写：听词 → 拆音 → 写块</h3>
        <ol>
          <li v-for="step in props.analysis.spelling_steps" :key="step">{{ step }}</li>
        </ol>
      </div>
    </div>
    <p class="syllable-cue"><b>{{ props.analysis.syllable_count_hint }} 个音节</b><span>{{ props.analysis.syllable_steps[0] }}</span></p>
    <p v-if="props.analysis.unknown_parts.length" class="unknown">暂时不能确定：{{ props.analysis.unknown_parts.map(part => part.text).join('、') }}</p>
    <p v-if="props.analysis.is_tricky" class="unknown">这是不规则高频词，需要按“心形词”步骤整体记忆。</p>
    <PronunciationPractice
      :key="props.analysis.word"
      :word="props.analysis.word"
      :phoneme="props.analysis.word_ipa || ''"
      :sound-hint="props.analysis.pronunciation_hint || props.analysis.matches[0]?.sound_hint"
      title="开麦跟读这个词"
      compact
    />
  </section>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import AudioPlayer from '@/components/AudioPlayer.vue'
import ColorCodedWord from '@/components/ColorCodedWord.vue'
import PronunciationPractice from '@/components/PronunciationPractice.vue'
import type { WordAnalysis } from '@/types/phonics'
import { buildAnalysisWordSegments } from '@/utils/wordSegments.mjs'

const props = defineProps<{
  analysis: WordAnalysis
  showIpa: boolean
}>()

const confidenceLabel: Record<WordAnalysis['confidence'], string> = {
  high: '规则匹配度高',
  review: '存在不确定性，需要核对',
  tricky: '含不规则部分',
}

const sourceLabel: Record<WordAnalysis['analysis_source'], string> = {
  'curated-course-word': '课程校订切分',
  'rule-heuristic': '规则推测，需核对词典',
}

const analysisSegments = computed(() => buildAnalysisWordSegments(
  props.analysis.word,
  props.analysis.matches,
  props.analysis.unknown_parts,
))
</script>

<style scoped>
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

.eyebrow {
  margin: 0;
  color: #0369a1;
  font-weight: 700;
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

.ipa-token { color: #6d28d9; font-weight: 800; }
.ipa-token.subdued { color: #64748b; font-weight: 650; }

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

@media (max-width: 760px) {
  .analysis-header,
  .analysis-columns {
    grid-template-columns: 1fr;
  }
}
</style>
