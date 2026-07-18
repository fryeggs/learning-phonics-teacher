<template>
  <section class="word-chain" aria-label="只换一个声音的单词链">
    <div class="chain-heading">
      <div>
        <strong>只换一个声音</strong>
        <small>其他音块都不动，找出能让单词变化的那一块。</small>
      </div>
      <span class="sound-change">{{ chain.before_phoneme }} → {{ chain.after_phoneme }}</span>
    </div>

    <div class="word-row">
      <div class="word-side">
        <small>原来的词</small>
        <div class="boxes" :aria-label="`原词 ${chain.from_word}`">
          <span
            v-for="(grapheme, index) in chain.from_grapheme_segments"
            :key="`from-${index}`"
            class="box"
            :class="{ changing: index === chain.changed_index }"
          >{{ display(grapheme) }}</span>
        </div>
        <b>{{ chain.from_word }}</b>
      </div>

      <span class="arrow" aria-hidden="true">→</span>

      <div class="word-side">
        <small>换音后的词</small>
        <div class="boxes" aria-label="换音后的三个声音格">
          <span
            v-for="(grapheme, index) in targetSegments"
            :key="`to-${index}`"
            class="box"
            :class="{
              changing: index === chain.changed_index,
              wrong: index === chain.changed_index && attemptedWrong && !completed,
              correct: index === chain.changed_index && completed,
            }"
          >{{ index === chain.changed_index ? (selected ? display(selected) : '?') : display(grapheme) }}</span>
        </div>
        <b v-if="completed">{{ targetWord }}</b>
        <b v-else class="hidden-word">答案先藏起来</b>
      </div>
    </div>

    <div class="choice-area">
      <span>选择要换进去的字母块：</span>
      <div class="choices">
        <button
          v-for="choice in choices"
          :key="choice"
          type="button"
          :disabled="completed"
          :aria-label="`选择字母块 ${display(choice)}`"
          @click="choose(choice)"
        >{{ display(choice) }}</button>
      </div>
    </div>

    <p v-if="completed" class="success" role="status">换对了！点着三个音块，再滑着读 {{ targetWord }}。</p>
    <p v-else-if="attemptedWrong" class="retry" role="status">这块会改变别的位置。再听目标音，只换发亮的这一格。</p>
  </section>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { scrambleTileIds } from '@/utils/soundTiles.mjs'

interface WordChain {
  from_word: string
  from_grapheme_segments: string[]
  from_phoneme_segments: string[]
  changed_index: number
  before_grapheme: string
  before_phoneme: string
  after_grapheme: string
  after_phoneme: string
}

const props = defineProps<{
  targetWord: string
  targetSegments: string[]
  chain: WordChain
}>()

const emit = defineEmits<{ completed: [value: boolean] }>()
const selected = ref('')
const attemptedWrong = ref(false)
const completed = ref(false)

const choices = computed(() => {
  const unique = Array.from(new Set([
    props.chain.after_grapheme,
    props.chain.before_grapheme,
    ...props.targetSegments,
    ...props.chain.from_grapheme_segments,
  ]))
  const ids = unique.map((value, index) => `${index}:${value}`)
  return scrambleTileIds(ids, `${props.chain.from_word}-${props.targetWord}`)
    .map(id => id.slice(id.indexOf(':') + 1))
})

const choose = (choice: string) => {
  if (completed.value) return
  selected.value = choice
  completed.value = choice === props.chain.after_grapheme
  attemptedWrong.value = !completed.value
  emit('completed', completed.value)
}

watch(() => [props.targetWord, props.chain.from_word], () => {
  selected.value = ''
  attemptedWrong.value = false
  completed.value = false
  emit('completed', false)
}, { immediate: true })

const display = (value: string) => value.replace('_', '…')
</script>

<style scoped>
.word-chain { display: grid; gap: 14px; border: 1px solid #c4b5fd; border-radius: 18px; background: #f5f3ff; padding: 16px; }
.chain-heading, .choice-area { display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; }
.chain-heading > div { display: grid; gap: 3px; }
.chain-heading strong { color: #5b21b6; }
.chain-heading small, .word-side small { color: #64748b; }
.sound-change { border-radius: 999px; background: #ede9fe; color: #5b21b6; padding: 6px 10px; font-weight: 850; }
.word-row { display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; gap: 14px; }
.word-side { display: grid; justify-items: center; gap: 8px; }
.word-side > b { min-height: 24px; color: #1e293b; font-size: 20px; }
.hidden-word { color: #64748b !important; font-size: 14px !important; }
.boxes, .choices { display: flex; justify-content: center; gap: 8px; flex-wrap: wrap; }
.box, .choices button { display: grid; min-width: 52px; min-height: 52px; place-items: center; border: 2px solid #94a3b8; border-radius: 13px; background: #fff; color: #334155; font-size: 22px; font-weight: 850; }
.box.changing { border-color: #7c3aed; box-shadow: 0 0 0 4px #ddd6fe; color: #6d28d9; }
.box.wrong { border-color: #dc2626; background: #fef2f2; }
.box.correct { border-color: #16a34a; background: #f0fdf4; color: #166534; }
.choices button { cursor: pointer; }
.choices button:hover:not(:disabled), .choices button:focus-visible { border-color: #7c3aed; background: #ede9fe; }
.choices button:disabled { cursor: default; opacity: .6; }
.arrow { color: #7c3aed; font-size: 32px; font-weight: 900; }
.choice-area > span { color: #334155; font-weight: 750; }
.success, .retry { margin: 0; border-radius: 10px; padding: 10px 12px; font-weight: 750; }
.success { background: #dcfce7; color: #166534; }
.retry { background: #fff7ed; color: #9a3412; }
@media (max-width: 620px) {
  .word-row { grid-template-columns: 1fr; }
  .arrow { transform: rotate(90deg); }
}
</style>
