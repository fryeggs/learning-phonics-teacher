<template>
  <section class="family-section">
    <div class="family-heading">
      <h2>{{ mode === 'spelling' ? '按字母找声音' : '按声音找拼写' }}</h2>
      <p>
        {{ mode === 'spelling'
          ? '先找到字母或字母组合，再比较它在不同单词中可能代表的声音。'
          : '先听清一个声音，再比较英语中哪些字母或组合可以写出这个音。' }}
      </p>
    </div>

    <div v-if="mode === 'spelling'" class="family-grid">
      <article v-for="family in spellingFamilies" :key="family.grapheme" class="family-card">
        <strong class="family-symbol">{{ family.grapheme }}</strong>
        <div class="sound-list">
          <div v-for="sound in family.sounds" :key="sound.phoneme" class="sound-chip">
            <span class="ipa-token" :class="{ subdued: !showIpa }">{{ sound.phoneme }}</span>
            <PhonemeAudio
              v-if="sound.audioUrls.length"
              :srcs="sound.audioUrls"
              :label="sound.playbackKind === 'human-sequence' ? '听组合音' : '听这个音'"
            />
            <AudioPlayer v-else :text="sound.anchorWord" label="听代表词" />
          </div>
        </div>
        <PhonicsFamilyExamples :examples="family.examples" />
      </article>
    </div>

    <div v-else class="family-grid">
      <article v-for="family in soundFamilies" :key="family.phoneme" class="family-card">
        <div class="family-sound">
          <strong class="family-symbol ipa-token" :class="{ subdued: !showIpa }">{{ family.phoneme }}</strong>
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
        <PhonicsFamilyExamples :examples="family.examples" />
      </article>
    </div>
  </section>
</template>

<script setup lang="ts">
import AudioPlayer from '@/components/AudioPlayer.vue'
import PhonemeAudio from '@/components/PhonemeAudio.vue'
import PhonicsFamilyExamples from '@/components/PhonicsFamilyExamples.vue'
import type { SoundFamily, SpellingFamily } from '@/utils/soundFamilies.mjs'

defineProps<{
  mode: 'spelling' | 'sound'
  spellingFamilies: SpellingFamily[]
  soundFamilies: SoundFamily[]
  showIpa: boolean
}>()
</script>

<style scoped>
.family-section,
.family-heading,
.sound-list {
  display: grid;
}

.family-section {
  gap: 16px;
}

.family-heading {
  gap: 4px;
}

.family-heading h2 {
  margin: 0;
  color: #0f172a;
}

.family-heading p {
  margin: 0;
  color: #64748b;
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

.ipa-token {
  color: #6d28d9;
  font-weight: 800;
}

.ipa-token.subdued {
  color: #64748b;
  font-weight: 650;
}

.chip-row {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
}

.sound-list {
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
</style>
