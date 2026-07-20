<template>
  <article class="rule-card">
    <div class="rule-head">
      <strong>{{ props.rule.grapheme }}</strong>
      <span class="ipa-token" :class="{ subdued: !props.showIpa }"><small>国际音标</small>{{ props.rule.phoneme }}</span>
    </div>
    <small class="technical-label">{{ props.rule.unit_title }}</small>
    <div class="sound-action">
      <PhonemeAudio
        v-if="props.rule.sound_audio_urls.length"
        :srcs="props.rule.sound_audio_urls"
        :label="props.rule.sound_playback_kind === 'human-sequence' ? '听组合音' : '听这个音'"
        :title="`播放 ${props.rule.phoneme} 的真人示范`"
      />
      <AudioPlayer
        v-else-if="props.rule.words[0]"
        :text="props.rule.words[0].word"
        :label="props.rule.sound_playback_kind === 'whole-word' ? '听整词' : '听代表词'"
        :title="`播放 ${props.rule.words[0].word}，在单词中确认这个发音`"
      />
    </div>
    <div class="approximation-block">
      <b>中文近似提示</b>
      <p>{{ props.rule.sound_hint }}</p>
      <small>先听音频再模仿；辅音不要在后面加“呃”。</small>
    </div>
    <div class="memory-block">
      <b>一句话记住</b>
      <p>{{ props.rule.memory_tip }}</p>
    </div>
    <div v-if="props.rule.words[0]" class="anchor-word">
      <b>代表词</b>
      <span><strong>{{ props.rule.words[0].word }}</strong> · {{ props.rule.words[0].meaning }}</span>
      <AudioPlayer :text="props.rule.words[0].word" title="播放代表词" />
    </div>
    <details v-if="props.rule.words[0]" class="practice-details">
      <summary>开麦跟读代表词</summary>
      <PronunciationPractice
        :word="props.rule.words[0].word"
        :phoneme="props.rule.words[0].word_ipa"
        :sound-hint="props.rule.sound_hint"
        title="听清后开麦跟读"
        compact
      />
    </details>
    <el-collapse>
      <el-collapse-item title="展开规则细节">
        <p>{{ props.rule.rule_summary }}</p>
        <p>{{ props.rule.teacher_tip }}</p>
      </el-collapse-item>
    </el-collapse>
  </article>
</template>

<script setup lang="ts">
import AudioPlayer from '@/components/AudioPlayer.vue'
import PhonemeAudio from '@/components/PhonemeAudio.vue'
import PronunciationPractice from '@/components/PronunciationPractice.vue'
import type { PhonicsRule } from '@/types/phonics'

const props = defineProps<{
  rule: PhonicsRule
  showIpa: boolean
}>()
</script>

<style scoped>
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

.ipa-token { color: #6d28d9; font-weight: 800; }
.ipa-token.subdued { color: #64748b; font-weight: 650; }
.rule-head .ipa-token { display: grid; gap: 2px; color: #0369a1; font-weight: 700; }
.rule-head .ipa-token small { color: #64748b; font-size: 11px; }

.memory-block p,
.rule-card :deep(.el-collapse-item__content) p {
  color: #475569;
  margin: 5px 0 0;
  line-height: 1.55;
}

.technical-label {
  color: #64748b;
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

.practice-details summary {
  color: #1d4ed8;
  cursor: pointer;
  font-weight: 800;
}

.rule-card :deep(.el-collapse) {
  border: 0;
}
</style>
