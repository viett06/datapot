<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { ArrowLeft, Bookmark, BookmarkCheck, HeartHandshake } from '@lucide/vue'
import { api } from '../api.js'
import Avatar from '../components/Avatar.vue'
import JourneyStrip from '../components/JourneyStrip.vue'
import PageState from '../components/PageState.vue'
import PraiseQuote from '../components/PraiseQuote.vue'
import { formatDate } from '../lib/labels.js'
import { visitorId } from '../session.js'

const route = useRoute()
const internal = Boolean(route.meta.reader)
const as = internal ? 'reader' : ''
const path = `/stories/${encodeURIComponent(route.params.slug)}`
const savedKey = `studycare.saved.${route.params.slug}`

const story = ref(null)
const error = ref('')
const saved = ref(localStorage.getItem(savedKey) === '1')
const saving = ref(false)
const thanks = ref({ sender_name: '', message: '' })
const thanksState = ref('')
const actionError = ref('')
const paragraphs = computed(() => story.value.body.split('\n\n'))

async function load() {
  error.value = ''
  try {
    story.value = await api('GET', path, { as })
    document.title = `${story.value.title} | Datapot`
  } catch (problem) {
    error.value = problem.message
  }
}

async function toggleSave() {
  saving.value = true
  actionError.value = ''
  try {
    const next = !saved.value
    const result = await api(next ? 'PUT' : 'POST', `${path}/${next ? 'save' : 'unsave'}`, { as, body: { visitor_id: visitorId() } })
    story.value.saves = result.saves
    saved.value = next
    localStorage.setItem(savedKey, next ? '1' : '0')
  } catch (problem) {
    actionError.value = problem.message
  } finally {
    saving.value = false
  }
}

async function sendThanks() {
  thanksState.value = 'sending'
  actionError.value = ''
  try {
    await api('POST', `${path}/thanks`, { as, body: { ...thanks.value, visitor_id: visitorId() } })
    thanksState.value = 'sent'
  } catch (problem) {
    thanksState.value = ''
    actionError.value = problem.message
  }
}
onMounted(load)
</script>

<template>
  <main class="wrap page">
    <PageState v-if="!story" :error="error" :retry="load" />
    <div v-else class="layout">
      <article class="stack-lg">
        <header class="stack">
          <RouterLink :to="internal ? { path: '/noi-bo', hash: route.hash } : '/cau-chuyen'" class="back"><ArrowLeft :size="17" /> Tất cả bài</RouterLink>
          <h1>{{ story.title }}</h1>
        </header>
        <JourneyStrip :before="story.progress_before" :after="story.progress_after" />
        <div class="prose"><p v-for="(paragraph, index) in paragraphs" :key="index">{{ paragraph }}</p></div>
      </article>

      <aside class="stack">
        <section class="card stack">
          <div class="author">
            <Avatar :name="story.student_name" :size="48" />
            <p><RouterLink v-if="!internal" :to="`/ho-so/${story.student_slug}`">{{ story.student_name }}</RouterLink><strong v-else>{{ story.student_name }}</strong>
              <small>{{ story.course_name }}, {{ formatDate(story.published_at) }}</small></p>
          </div>
          <button type="button" class="btn btn-block" :class="saved ? 'btn-line' : 'btn-primary'" :aria-pressed="saved" :disabled="saving" @click="toggleSave">
            <component :is="saved ? BookmarkCheck : Bookmark" :size="18" />
            {{ saved ? 'Đã lưu' : 'Lưu bài' }}<template v-if="story.saves"> ({{ story.saves }})</template>
          </button>
        </section>
        <PraiseQuote v-if="story.praise" :praise="story.praise" />
      </aside>

      <section class="card stack thanks">
        <p v-if="thanksState === 'sent'" class="notice" role="status"><HeartHandshake :size="18" /> Đã gửi tới {{ story.student_name }}.</p>
        <form v-else class="stack" @submit.prevent="sendThanks">
          <h2>Gửi lời cảm ơn tới {{ story.student_name }}</h2>
          <textarea v-model="thanks.message" class="input" rows="2" required minlength="2" maxlength="280" aria-label="Lời cảm ơn" placeholder="Bạn đã áp dụng được gì từ bài này?" />
          <div class="row">
            <input v-model="thanks.sender_name" class="input name" maxlength="80" placeholder="Tên của bạn (không bắt buộc)" aria-label="Tên của bạn">
            <button class="btn btn-line" :disabled="thanksState === 'sending'">Gửi lời cảm ơn</button>
          </div>
          <p class="small muted">Chỉ tác giả đọc được, không hiện công khai.</p>
        </form>
        <p v-if="actionError" class="notice notice-red" role="alert">{{ actionError }}</p>
      </section>
    </div>
  </main>
</template>

<style scoped>
.layout { display: grid; grid-template-columns: minmax(0, 1fr) 320px; gap: 36px 56px; align-items: start; }
article, .thanks { grid-column: 1; }
aside { grid-column: 2; grid-row: 1 / span 2; position: sticky; top: 28px; }
.back { display: inline-flex; align-items: center; gap: 6px; justify-self: start; font-size: 14.5px; text-decoration: none; }
.back:hover { text-decoration: underline; }
.prose { font-size: 17.5px; line-height: 1.75; color: var(--ink); max-width: 42em; }
.author { display: flex; align-items: center; gap: 13px; line-height: 1.35; }
.author a, .author strong { font-weight: 700; color: var(--ink); }
.author small { display: block; margin-top: 2px; font-size: 13.5px; color: var(--muted); }
.name { flex: 1 1 200px; width: auto; }
@media (max-width: 900px) {
  .layout { grid-template-columns: minmax(0, 1fr); gap: 28px; }
  aside { grid-column: 1; grid-row: auto; position: static; }
}
</style>
