<template>
  <main class="home-page">
    <section class="hero">
      <div class="hero-content">
        <p class="eyebrow">系统学习，自然拼读</p>
        <h1>自然拼读英语老师</h1>
        <p class="subtitle">
          从字母组合到读音，再从声音回到拼写。老师会讲解、练习、纠错，并安排多轮复测。
        </p>
        <p class="foundation-note">
          英语有 5 个主要元音字母 a、e、i、o、u，y 有时也作元音；另有 21 个辅音字母。26 个字母和字母组合共同表示约 44 个音素。
        </p>
        <div class="hero-actions">
          <router-link class="primary-link" to="/login">登录</router-link>
          <router-link class="secondary-link" to="/register">创建学习账号</router-link>
        </div>
      </div>
      <div class="word-board" aria-label="自然拼读示例">
        <div v-for="card in cards" :key="card.word" class="word-card">
          <span class="word">{{ card.word }}</span>
          <span class="rule">{{ card.rule }} <AudioPlayer :text="card.word" title="播放标准发音" /></span>
          <span class="hint">{{ card.hint }}</span>
        </div>
      </div>
    </section>
  </main>
</template>

<script setup lang="ts">
import AudioPlayer from '@/components/AudioPlayer.vue'

const cards = [
  { word: 'cat', rule: '短元音 a', hint: 'c - a - t' },
  { word: 'cake', rule: 'a_e', hint: '分离元音组合' },
  { word: 'night', rule: 'igh', hint: '长元音 i' },
  { word: 'star', rule: 'ar', hint: 'r 控制元音' }
]
</script>

<style scoped>
.home-page {
  min-height: 100vh;
  background: #f8fafc;
}

.hero {
  min-height: 100vh;
  display: grid;
  grid-template-columns: minmax(0, 1.1fr) minmax(320px, 0.9fr);
  gap: 40px;
  align-items: center;
  padding: 48px clamp(24px, 7vw, 96px);
}

.eyebrow {
  color: #0369a1;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0;
}

h1 {
  margin: 10px 0 18px;
  font-size: clamp(42px, 7vw, 86px);
  line-height: 0.95;
  color: #0f172a;
  letter-spacing: 0;
}

.subtitle {
  max-width: 680px;
  font-size: 20px;
  line-height: 1.6;
  color: #475569;
}

.foundation-note {
  max-width: 680px;
  color: #1e293b;
  line-height: 1.7;
  border-left: 4px solid #dc2626;
  padding-left: 14px;
}

.hero-actions {
  margin-top: 28px;
  display: flex;
  gap: 14px;
  flex-wrap: wrap;
}

.primary-link,
.secondary-link {
  border-radius: 8px;
  padding: 12px 18px;
  text-decoration: none;
  font-weight: 700;
}

.primary-link {
  background: #2563eb;
  color: #fff;
}

.secondary-link {
  border: 1px solid #94a3b8;
  color: #1e293b;
}

.word-board {
  display: grid;
  gap: 14px;
}

.word-card {
  border: 1px solid #dbe3ef;
  border-radius: 8px;
  padding: 20px;
  background: #ffffff;
  display: grid;
  grid-template-columns: 110px 1fr;
  gap: 8px 18px;
  align-items: baseline;
}

.word {
  font-size: 42px;
  font-weight: 800;
  color: #0f172a;
}

.rule {
  color: #0369a1;
  font-weight: 700;
}

.hint {
  grid-column: 2;
  color: #64748b;
}

@media (max-width: 860px) {
  .hero {
    grid-template-columns: 1fr;
  }
}
</style>
