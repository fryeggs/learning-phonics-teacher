<template>
  <main class="auth-page">
    <section class="auth-card" :style="{ width: `min(${maxWidth}, 100%)` }">
      <header class="auth-header">
        <p class="eyebrow">{{ eyebrow }}</p>
        <h1>{{ title }}</h1>
        <p class="subtitle" :class="{ 'subtitle--roomy': roomySubtitle }">{{ subtitle }}</p>
      </header>
      <slot />
    </section>
  </main>
</template>

<script setup lang="ts">
withDefaults(defineProps<{
  eyebrow: string
  title: string
  subtitle: string
  maxWidth?: string
  roomySubtitle?: boolean
}>(), {
  maxWidth: '460px',
  roomySubtitle: false,
})
</script>

<style>
.auth-page {
  min-height: 100vh;
  display: grid;
  place-items: center;
  padding: 24px;
  background: #f8fafc;
}

.auth-card {
  border: 1px solid #dbe3ef;
  border-radius: 8px;
  background: #fff;
  padding: 28px;
}

.auth-card .eyebrow {
  margin: 0;
  color: #0369a1;
  font-weight: 700;
}

.auth-card h1 {
  margin: 8px 0;
  color: #0f172a;
}

.auth-card .subtitle,
.auth-card .switch {
  color: #64748b;
}

.auth-card .subtitle--roomy {
  line-height: 1.65;
}

.auth-card .auth-form {
  display: grid;
  gap: 14px;
  margin: 22px 0;
}

:where(.auth-card) label {
  display: grid;
  gap: 7px;
  color: #334155;
  font-weight: 700;
}

:where(.auth-card) input {
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  padding: 12px;
  font: inherit;
}

:where(.auth-card) button {
  border: 0;
  border-radius: 8px;
  padding: 12px;
  background: #2563eb;
  color: #fff;
  font-weight: 700;
  cursor: pointer;
}

:where(.auth-card) button:disabled {
  opacity: 0.7;
}
</style>
