<template>
  <section class="sound-builder" :aria-label="mode === 'encoding' ? '听音拼写字母格' : '音素格拼词'">
    <div class="builder-heading">
      <div>
        <strong>{{ mode === 'encoding' ? '听声音，把字母块排进格子' : '把音块放进格子' }}</strong>
        <small>{{ mode === 'encoding' ? '不用会打字；先听整词，再从左到右排。' : '可以拖动，点一下也能放进音素格。' }}</small>
      </div>
      <el-button v-if="placedCount" text @click="reset">重来</el-button>
    </div>

    <div class="sound-boxes" :aria-label="`${segments.length} 个发音格`">
      <button
        v-for="(segment, index) in placed"
        :key="`box-${index}`"
        class="sound-box"
        :class="segment?.role || 'empty'"
        type="button"
        :aria-label="segment ? `第 ${index + 1} 格是 ${displayGrapheme(segment.grapheme)}，点击取出` : `第 ${index + 1} 个空格`"
        @dragover.prevent
        @drop="dropInto(index)"
        @click="removeFromBox(index)"
      >
        <strong>{{ segment ? displayGrapheme(segment.grapheme) : index + 1 }}</strong>
        <span v-if="segment">{{ segment.role_label }}</span>
      </button>
    </div>

    <div class="sound-tiles" aria-label="待放置的字母块">
      <button
        v-for="tile in availableTiles"
        :key="tile.id"
        draggable="true"
        type="button"
        class="sound-tile"
        :class="tile.segment.role"
        :aria-label="`字母块 ${displayGrapheme(tile.segment.grapheme)}，点击放入下一个空格`"
        @dragstart="startDrag(tile.id)"
        @click="placeNext(tile.id)"
      >
        {{ displayGrapheme(tile.segment.grapheme) }}
      </button>
    </div>

    <p v-if="mode === 'encoding' && isComplete" class="complete-cue">格子已放满，提交后再核对拼写。</p>
    <p v-else-if="isCorrectOrder" class="blend-cue">
      <span>← 点每格</span><b>再从左向右滑着读：{{ word }}</b><span>滑起来 →</span>
    </p>
    <p v-else-if="isComplete" class="order-cue">顺序还差一点。点格子把音块拿出来，再按从左到右重排。</p>
  </section>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { scrambleTileIds, spellingAnswerFromSegments } from '@/utils/soundTiles.mjs'

interface SoundSegment {
  grapheme: string
  phoneme: string
  sound_hint: string
  role: string
  role_label: string
}

const props = withDefaults(defineProps<{
  word: string
  segments: SoundSegment[]
  mode?: 'practice' | 'encoding'
  modelValue?: string
}>(), {
  mode: 'practice',
  modelValue: '',
})
const emit = defineEmits<{ 'update:modelValue': [value: string] }>()
const placed = ref<Array<SoundSegment | null>>([])
const tileIds = ref<string[]>([])
const draggingId = ref<string | null>(null)

const tiles = computed(() => props.segments.map((segment, index) => ({ id: `${index}-${segment.grapheme}`, segment })))
const availableTiles = computed(() => tileIds.value
  .map(id => tiles.value.find(tile => tile.id === id))
  .filter((tile): tile is { id: string; segment: SoundSegment } => Boolean(tile)))
const placedCount = computed(() => placed.value.filter(Boolean).length)
const isComplete = computed(() => placed.value.length > 0 && placedCount.value === placed.value.length)
const isCorrectOrder = computed(() => isComplete.value && placed.value.every((segment, index) => segment === props.segments[index]))

const reset = () => {
  placed.value = props.segments.map(() => null)
  tileIds.value = scrambleTileIds(tiles.value.map(tile => tile.id), props.word)
  draggingId.value = null
  if (props.mode === 'encoding') emit('update:modelValue', '')
}

watch(() => [props.word, props.segments], reset, { immediate: true, deep: true })

const startDrag = (id: string) => {
  draggingId.value = id
}

const put = (id: string, boxIndex: number) => {
  const tile = tiles.value.find(item => item.id === id)
  if (!tile || !tileIds.value.includes(id) || placed.value[boxIndex]) return
  placed.value[boxIndex] = tile.segment
  tileIds.value = tileIds.value.filter(item => item !== id)
}

const placeNext = (id: string) => {
  const boxIndex = placed.value.findIndex(item => !item)
  if (boxIndex >= 0) put(id, boxIndex)
}

const dropInto = (index: number) => {
  if (draggingId.value) put(draggingId.value, index)
  draggingId.value = null
}

const removeFromBox = (index: number) => {
  const segment = placed.value[index]
  if (!segment) return
  const tile = tiles.value.find(item => item.segment === segment && !tileIds.value.includes(item.id))
  if (tile) tileIds.value.push(tile.id)
  placed.value[index] = null
}

watch(placed, () => {
  if (props.mode !== 'encoding') return
  emit('update:modelValue', spellingAnswerFromSegments(
    placed.value.map(segment => segment ? {
      grapheme: segment.grapheme,
      expectedIndex: props.segments.indexOf(segment),
    } : null),
    props.word,
  ))
}, { deep: true })

const displayGrapheme = (value: string) => value.replace('_', '…')
</script>

<style scoped>
.sound-builder { display: grid; gap: 12px; padding: 14px; border: 1px solid #bae6fd; border-radius: 16px; background: #f0f9ff; }
.builder-heading { display: flex; justify-content: space-between; align-items: center; gap: 12px; }
.builder-heading div { display: grid; gap: 3px; }
.builder-heading strong { color: #0c4a6e; }
.builder-heading small { color: #475569; }
.sound-boxes, .sound-tiles { display: flex; flex-wrap: wrap; justify-content: center; gap: 9px; }
.sound-box, .sound-tile { min-width: 64px; min-height: 64px; border: 2px solid #94a3b8; border-radius: 14px; background: #fff; color: #334155; cursor: pointer; }
.sound-box { display: grid; place-items: center; align-content: center; gap: 2px; }
.sound-box strong, .sound-tile { font-size: 24px; font-weight: 850; }
.sound-box span { font-size: 11px; }
.sound-box.empty { border-style: dashed; color: #94a3b8; }
.vowel, .vowel-team { border-color: #e11d48; background: #fff1f2; color: #be123c; }
.consonant, .consonant-team { border-color: #2563eb; background: #eff6ff; color: #1d4ed8; }
.silent { border-color: #64748b; background: #f1f5f9; color: #475569; text-decoration: line-through; }
.ending { border-color: #9333ea; background: #faf5ff; color: #7e22ce; }
.irregular { border-color: #d97706; background: #fffbeb; color: #b45309; }
.blend-cue { display: flex; justify-content: space-between; gap: 8px; margin: 0; color: #0369a1; text-align: center; }
.blend-cue b { color: #0f172a; }
.order-cue { margin: 0; color: #b45309; text-align: center; font-weight: 750; }
.complete-cue { margin: 0; color: #0369a1; text-align: center; font-weight: 750; }
@media (max-width: 560px) { .sound-box, .sound-tile { min-width: 54px; min-height: 56px; } .blend-cue span { display: none; } }
@media (prefers-reduced-motion: reduce) { * { scroll-behavior: auto !important; transition: none !important; } }
</style>
