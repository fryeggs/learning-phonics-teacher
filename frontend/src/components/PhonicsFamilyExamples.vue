<template>
  <ul class="family-examples">
    <li v-for="example in examples" :key="example.word">
      <b>{{ example.word }}</b><span>{{ example.meaning }}</span>
      <AudioPlayer :text="example.word" :title="`播放 ${example.word}`" />
    </li>
  </ul>
</template>

<script setup lang="ts">
import AudioPlayer from '@/components/AudioPlayer.vue'
import type { SoundFamilyExample } from '@/utils/soundFamilies.mjs'

defineProps<{ examples: SoundFamilyExample[] }>()
</script>

<style scoped>
.family-examples {
  display: grid;
  gap: 8px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.family-examples li {
  min-height: 34px;
  display: grid;
  grid-template-columns: minmax(70px, auto) 1fr auto;
  align-items: center;
  gap: 8px;
  border-top: 1px solid #eef2f7;
  padding-top: 8px;
}

.family-examples b {
  color: #0f172a;
}

.family-examples span {
  color: #475569;
}
</style>
