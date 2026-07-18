<template>
  <section class="story-card">
    <header>
      <p class="eyebrow">读一读 · 想一想</p>
      <h2>{{ story.title }}</h2>
      <p>{{ story.teacher_note }}</p>
    </header>

    <div class="story-lines" aria-label="可解码微故事">
      <div v-for="sentence in story.sentences" :key="sentence" class="story-line">
        <p>
          <template v-for="(token, index) in tokenize(sentence)" :key="`${sentence}-${index}`">
            <button
              v-if="isWord(token)"
              type="button"
              class="story-word"
              :class="{ heart: isHeartWord(token), active: focusedWord === normalize(token) }"
              @click="focus(token)"
            >{{ token }}<sup v-if="isHeartWord(token)">♥</sup></button>
            <span v-else>{{ token }}</span>
          </template>
        </p>
        <div class="sentence-actions">
          <AudioPlayer :text="sentence" label="听这一句" title="播放故事句子" type="sentence" />
          <el-button type="primary" plain @click="shadowSentence = sentence">跟读这句</el-button>
        </div>
      </div>
    </div>

    <PronunciationPractice
      v-if="shadowSentence"
      :key="shadowSentence"
      :word="shadowSentence"
      title="听完后，开麦跟读整句"
      start-label="开麦跟读这句"
      compact
    />

    <p class="tap-note">逐词听读：点一个词，只在卡住的地方请老师帮忙。</p>
    <aside v-if="focusedHelp" class="word-help">
      <div>
        <strong>{{ focusedHelp.word }}</strong>
        <span>{{ focusedHelp.message }}</span>
      </div>
      <AudioPlayer :text="focusedHelp.word" label="听这个词" type="word" />
      <ColorCodedWord
        v-if="focusedHelp.sound_map.length"
        :word="focusedHelp.word"
        :segments="focusedSegments"
        size="heading"
        :show-legend="false"
      />
      <p v-if="focusedHelp.sound_map.length">{{ focusedHelp.blend_text }}</p>
      <p v-if="focusedHelp.word_ipa" class="word-ipa">整词国际音标：{{ focusedHelp.word_ipa }}</p>
    </aside>

    <p v-if="story.heart_words.length" class="heart-note">
      <b>♥ 心形词：</b>{{ story.heart_words.join('、') }}。这些词先听整词，不硬套规则。
    </p>
  </section>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import AudioPlayer from '@/components/AudioPlayer.vue'
import ColorCodedWord from '@/components/ColorCodedWord.vue'
import PronunciationPractice from '@/components/PronunciationPractice.vue'
import { buildStudyWordSegments } from '@/utils/wordSegments.mjs'

interface StoryHelp {
  word: string
  is_heart_word: boolean
  message: string
  sound_map: Array<{ grapheme: string; phoneme: string; sound_hint: string; role: string; role_label: string }>
  blend_text: string
  word_ipa: string | null
}

const props = defineProps<{
  story: {
    id: string
    title: string
    sentences: string[]
    heart_words: string[]
    teacher_note: string
    word_help: Record<string, StoryHelp>
  }
}>()

const focusedWord = ref('')
const shadowSentence = ref('')
const normalize = (word: string) => word.toLowerCase().replace(/[^a-z']/g, '')
const isWord = (token: string) => /^[A-Za-z']+$/.test(token)
const tokenize = (sentence: string) => sentence.match(/[A-Za-z']+|[^A-Za-z']+/g) || []
const isHeartWord = (word: string) => props.story.heart_words.includes(normalize(word))
const focus = (word: string) => { focusedWord.value = normalize(word) }
const focusedHelp = computed(() => props.story.word_help[focusedWord.value] || null)
const focusedSegments = computed(() => focusedHelp.value
  ? buildStudyWordSegments(focusedHelp.value.word, focusedHelp.value.sound_map)
  : [])

watch(() => props.story.id, () => {
  focusedWord.value = ''
  shadowSentence.value = ''
})
</script>

<style scoped>
.story-card { display: grid; gap: 18px; border: 1px solid #bbf7d0; border-radius: 20px; background: linear-gradient(145deg, #f0fdf4, #eff6ff); padding: clamp(16px, 4vw, 28px); }
.story-card header p { margin: 7px 0 0; color: #475569; }
.eyebrow { margin: 0 !important; color: #15803d !important; font-weight: 800; }
h2 { margin: 2px 0 0; color: #14532d; font-size: 28px; }
.story-lines { display: grid; gap: 12px; }
.story-line { display: flex; align-items: center; justify-content: space-between; gap: 12px; border-radius: 14px; background: #fff; padding: 12px 14px; }
.story-line p { margin: 0; color: #0f172a; font-size: clamp(24px, 4vw, 34px); line-height: 1.65; }
.sentence-actions { display: flex; gap: 8px; flex-wrap: wrap; }
.story-word { position: relative; border: 0; border-bottom: 3px solid transparent; background: transparent; color: inherit; font: inherit; font-weight: 750; cursor: pointer; padding: 0 2px; }
.story-word:hover, .story-word.active { border-bottom-color: #2563eb; color: #1d4ed8; }
.story-word.heart { color: #b45309; }
.story-word sup { color: #e11d48; font-size: 11px; }
.tap-note { margin: 0; color: #0369a1; font-weight: 700; }
.word-help { display: grid; gap: 10px; border-left: 5px solid #3b82f6; border-radius: 12px; background: #fff; padding: 14px; }
.word-help > div { display: flex; align-items: baseline; gap: 12px; flex-wrap: wrap; }
.word-help > div strong { font-size: 28px; color: #1d4ed8; }
.word-help span, .word-help p { color: #475569; }
.word-help .word-ipa { color: #6d28d9; font-weight: 800; }
.heart-note { margin: 0; color: #7c2d12; font-size: 14px; }
@media (max-width: 640px) { .story-line { align-items: flex-start; flex-direction: column; } }
</style>
