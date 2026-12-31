<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowLeft, ArrowRight, X } from '@lucide/vue'
import { api } from '../api.js'

const id = useRoute().params.id
const router = useRouter()
const cards = ref(null)
const error = ref('')
const index = ref(0)
const card = computed(() => cards.value?.[index.value])

const move = (by) => { index.value = Math.min(Math.max(index.value + by, 0), cards.value.length - 1) }
const leave = () => router.push(`/quan-ly/lop/${id}`)
function onKey(event) {
  if (event.key === 'Escape') leave()
  else if (cards.value?.length && ['ArrowRight', ' ', 'PageDown'].includes(event.key)) { event.preventDefault(); move(1) }
  else if (cards.value?.length && ['ArrowLeft', 'PageUp'].includes(event.key)) move(-1)
}
onMounted(async () => {
  addEventListener('keydown', onKey)
  try {
    cards.value = (await api('GET', `/classes/${id}`, { as: 'staff' })).projects.filter((item) => item.praise)
  } catch (problem) {
    error.value = problem.message
  }
})
onBeforeUnmount(() => removeEventListener('keydown', onKey))
</script>

<template>
  <main class="stage">
    <button type="button" class="icon close" aria-label="Đóng" @click="leave"><X :size="24" /></button>
    <p v-if="error">{{ error }}</p>
    <p v-else-if="cards && !card">Chưa có lời nhận xét nào được ký.</p>
    <article v-else-if="card" :key="card.id" aria-live="polite">
      <h1>{{ card.student_name }}</h1>
      <blockquote>“{{ card.praise.text }}”</blockquote>
      <p class="by">{{ card.praise.lecturer }}</p>
      <p v-if="card.insight?.progress_before" class="path"><span>{{ card.insight.progress_before }}</span><strong><ArrowRight :size="30" />{{ card.insight.progress_after }}</strong></p>
    </article>
    <nav v-if="cards?.length > 1" aria-label="Chuyển học viên">
      <button type="button" class="icon" aria-label="Học viên trước" :disabled="index === 0" @click="move(-1)"><ArrowLeft :size="24" /></button>
      <span>{{ index + 1 }} / {{ cards.length }}</span>
      <button type="button" class="icon" aria-label="Học viên tiếp theo" :disabled="index === cards.length - 1" @click="move(1)"><ArrowRight :size="24" /></button>
    </nav>
  </main>
</template>

<style scoped>
.stage { min-height: 100vh; min-height: 100dvh; display: grid; place-items: center; padding: 72px 6vw 96px; background: var(--ink); color: #cfd8e8; }
article { width: min(100%, 1100px); display: grid; gap: clamp(18px, 3vh, 34px); animation: rise .5s ease-out; }
h1 { color: var(--gold); font-size: clamp(26px, 3.4vw, 48px); }
blockquote { color: #fff; font-size: clamp(30px, 5vw, 72px); line-height: 1.22; font-weight: 700; letter-spacing: -.02em; text-wrap: balance; }
.by { font-size: clamp(18px, 1.8vw, 26px); }
.path { display: flex; align-items: center; gap: 10px 18px; flex-wrap: wrap; padding-top: clamp(18px, 3vh, 34px); border-top: 1px solid rgba(255, 255, 255, .18); font-size: clamp(17px, 1.7vw, 25px); }
.path svg { color: var(--gold); }
.path strong { display: flex; align-items: center; gap: 14px; color: #fff; font-weight: 600; }
.icon { display: grid; place-items: center; width: 50px; height: 50px; border: 0; border-radius: 50%; background: rgba(255, 255, 255, .1); color: #fff; }
.icon:hover:not(:disabled) { background: rgba(255, 255, 255, .22); }
.close { position: fixed; top: 20px; right: 20px; }
nav { position: fixed; bottom: 24px; display: flex; align-items: center; gap: 18px; font-variant-numeric: tabular-nums; }
@keyframes rise { from { opacity: 0; transform: translateY(14px); } }
</style>
