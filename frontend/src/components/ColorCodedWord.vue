<template>
  <div class="coded-word-block">
    <span class="coded-word" :class="`size-${size}`" :aria-label="description">
      <span
        v-for="(segment, index) in segments"
        :key="`${segment.start}-${segment.end}-${index}`"
        class="word-segment"
        :class="[segment.role, { 'split-part': segment.groupLabel }]"
        :title="segmentTitle(segment)"
      >
        {{ segment.text }}<sup v-if="segment.groupLabel">{{ segment.groupLabel }}</sup>
      </span>
    </span>
    <ul v-if="showLegend && legend.length" class="segment-legend" aria-label="拼读颜色图例">
      <li v-for="item in legend" :key="item.role">
        <i :class="item.role" aria-hidden="true"></i>
        <span>{{ item.roleLabel }}</span>
      </li>
      <li v-if="hasSplitGroup" class="split-legend"><b>1</b><span>相同数字表示同一个分离元音组合</span></li>
    </ul>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'

interface DisplaySegment {
  text: string
  role: string
  roleLabel: string
  phoneme?: string
  groupLabel?: string
  start: number
  end: number
}

const props = withDefaults(defineProps<{
  word: string
  segments: DisplaySegment[]
  size?: 'hero' | 'heading' | 'inline'
  showLegend?: boolean
}>(), {
  size: 'inline',
  showLegend: false,
})

const roleOrder = ['vowel', 'vowel-team', 'consonant', 'consonant-team', 'ending', 'silent', 'irregular', 'unknown']
const legend = computed(() => {
  const unique = new Map(props.segments.map(segment => [segment.role, segment.roleLabel]))
  return roleOrder.filter(role => unique.has(role)).map(role => ({ role, roleLabel: unique.get(role)! }))
})
const hasSplitGroup = computed(() => props.segments.some(segment => segment.groupLabel))
const description = computed(() => `${props.word}，拼读拆分：${props.segments.map(segment => {
  const sound = segment.phoneme ? `，读音 ${segment.phoneme}` : ''
  const group = segment.groupLabel ? `，分离组合第 ${segment.groupLabel} 组` : ''
  return `${segment.text}，${segment.roleLabel}${sound}${group}`
}).join('；')}`)

const segmentTitle = (segment: DisplaySegment) => [
  segment.roleLabel,
  segment.phoneme || '',
  segment.groupLabel ? `分离组合 ${segment.groupLabel}` : '',
].filter(Boolean).join(' · ')
</script>

<style scoped>
.coded-word-block {
  display: grid;
  justify-items: start;
  gap: 10px;
  min-width: 0;
}

.coded-word {
  display: inline-flex;
  align-items: flex-end;
  flex-wrap: wrap;
  gap: 0.1em;
  max-width: 100%;
  color: #344054;
  font-weight: 850;
  line-height: 1.18;
  letter-spacing: 0.01em;
}

.size-hero { font-size: clamp(2.75rem, 8vw, 4rem); }
.size-heading { font-size: clamp(2rem, 5vw, 2.5rem); }
.size-inline { font-size: 1.25rem; }

.word-segment {
  position: relative;
  display: inline-block;
  border: 0.055em solid currentColor;
  border-bottom-width: 0.15em;
  border-radius: 0.2em;
  padding: 0.03em 0.11em 0.045em;
  box-shadow: 0 0.04em 0.1em rgb(15 23 42 / 12%);
}

.word-segment sup {
  position: absolute;
  top: -0.65em;
  right: -0.16em;
  display: inline-grid;
  width: 1.25em;
  height: 1.25em;
  place-items: center;
  border-radius: 50%;
  background: currentColor;
  color: #fff;
  font-size: 0.26em;
  line-height: 1;
}

.vowel { color: #b91c1c; background: #fee2e2; }
.vowel-team { color: #be123c; background: #ffe4e6; border-bottom-style: double; }
.consonant { color: #1d4ed8; background: #dbeafe; }
.consonant-team { color: #4338ca; background: #e0e7ff; border-bottom-style: double; }
.ending { color: #7e22ce; background: #f3e8ff; border-bottom-style: dashed; }
.silent { color: #475569; background: #e2e8f0; border-bottom-style: dotted; text-decoration: line-through; }
.irregular { color: #b45309; background: #fef3c7; text-decoration-line: underline; text-decoration-style: wavy; text-underline-offset: 0.16em; }
.unknown { color: #334155; background: #e2e8f0; border-bottom-style: dashed; }

.segment-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 7px 12px;
  margin: 0;
  padding: 0;
  color: #475467;
  font-size: 13px;
  font-weight: 700;
  list-style: none;
}

.segment-legend li {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}

.segment-legend i {
  width: 18px;
  height: 12px;
  border: 1px solid currentColor;
  border-bottom-width: 3px;
  border-radius: 3px;
}

.segment-legend i.vowel-team,
.segment-legend i.consonant-team { border-bottom-style: double; }
.segment-legend i.ending,
.segment-legend i.unknown { border-bottom-style: dashed; }
.segment-legend i.silent { border-bottom-style: dotted; }
.segment-legend i.irregular { border-bottom-style: dotted; }

.split-legend b {
  display: inline-grid;
  width: 17px;
  height: 17px;
  place-items: center;
  border-radius: 50%;
  background: #c11574;
  color: #fff;
  font-size: 11px;
}
</style>
