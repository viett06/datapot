<script setup>
import { computed, onMounted, ref } from 'vue'
import { Copy, TriangleAlert } from '@lucide/vue'
import { api } from '../api.js'
import CopyButton from '../components/CopyButton.vue'
import PageState from '../components/PageState.vue'
import { formatDate, LEVELS } from '../lib/labels.js'

const company = ref(null)
const terms = ref('')
const error = ref('')
const message = ref('')
const busy = ref(false)
const picked = ref({})
const readerUrl = computed(() => `${location.origin}/noi-bo#${encodeURIComponent(company.value.reader_token)}`)

async function load() {
  error.value = ''
  try {
    company.value = await api('GET', '/company', { as: 'staff' })
    terms.value = company.value.sensitive_terms.join('\n')
  } catch (problem) {
    error.value = problem.message
  }
}
async function run(action) {
  busy.value = true
  error.value = message.value = ''
  try {
    message.value = await action()
  } catch (problem) {
    error.value = problem.message
  } finally {
    busy.value = false
  }
}
const apply = (item) => run(async () => {
  const level = picked.value[item.id]
  const { withdrawn } = await api('PUT', `/company/classes/${item.id}/share-level`, { as: 'staff', body: { level } })
  item.share_level = level
  delete picked.value[item.id]
  return `Lớp ${item.code}: ${LEVELS[level].name.toLowerCase()}.${withdrawn ? ` Đã rút ${withdrawn} bài không còn hợp mức mới.` : ''}`
})
const saveTerms = () => run(async () => {
  const list = terms.value.split('\n').map((term) => term.trim()).filter(Boolean)
  const saved = await api('PUT', '/company/sensitive-terms', { as: 'staff', body: { terms: list } })
  terms.value = saved.terms.join('\n')
  return `Đã lưu ${saved.terms.length} cụm từ. Áp dụng cho mọi bài chưa đăng.`
})
onMounted(load)
</script>

<template>
  <main class="wrap page">
    <PageState v-if="!company" :error="error" :retry="load" />
    <div v-else class="stack-lg">
      <header><h1>Mức chia sẻ của {{ company.name }}</h1><p class="muted lead">Chưa chọn mức thì học viên của lớp chưa đăng được bài nào.</p></header>
      <div class="live" aria-live="polite"><p v-if="message" class="notice">{{ message }}</p><p v-if="error" class="notice notice-red" role="alert">{{ error }}</p></div>
      <section v-for="item in company.classes" :key="item.id" class="card stack">
        <div class="row between"><div><h2>{{ item.course_name }}</h2><p class="small muted">{{ item.code }}, buổi cuối {{ formatDate(item.ends_on) }}</p></div>
          <span v-if="!item.share_level" class="tag tag-gold"><TriangleAlert :size="14" /> Chưa chọn</span></div>
        <fieldset :disabled="busy">
          <legend class="sr">Mức chia sẻ của lớp {{ item.code }}</legend>
          <label v-for="(level, key) in LEVELS" :key="key" class="level">
            <input type="radio" :name="`level-${item.id}`" :checked="(picked[item.id] ?? item.share_level) === key" @change="picked[item.id] = key">
            <span><strong>{{ level.name }}</strong><small>{{ level.note }}</small></span>
          </label>
        </fieldset>
        <div v-if="picked[item.id] && picked[item.id] !== item.share_level" class="row">
          <button type="button" class="btn btn-primary btn-sm" :disabled="busy" @click="apply(item)">Áp dụng mức này</button>
          <button type="button" class="btn btn-text btn-sm" :disabled="busy" @click="delete picked[item.id]">Hủy</button>
          <span v-if="item.share_level" class="small muted">Bài đang đăng không còn hợp mức mới sẽ được rút ngay.</span>
        </div>
      </section>
      <div class="two">
        <form class="card stack" @submit.prevent="saveTerms">
          <h2>Cụm từ luôn phải che</h2>
          <p class="small muted">Tên khách hàng, dự án, sản phẩm nội bộ. Mỗi dòng một cụm.</p>
          <textarea v-model="terms" class="input" rows="6" aria-label="Cụm từ luôn phải che" />
          <div><button class="btn btn-primary btn-sm" :disabled="busy">Lưu danh sách</button></div>
        </form>
        <section class="card stack">
          <h2>Trang nội bộ</h2>
          <p class="small muted">Gửi link này cho đồng nghiệp qua Teams hoặc email. Ai có link đều đọc được bài nội bộ của công ty.</p>
          <div class="row"><CopyButton :text="readerUrl" class="btn-line"><Copy :size="16" /> Sao chép link</CopyButton><a class="btn btn-text btn-sm" :href="readerUrl" target="_blank" rel="noopener noreferrer">Mở trang nội bộ</a></div>
        </section>
      </div>
    </div>
  </main>
</template>

<style scoped>
.lead { margin-top: 8px; }
.live:empty { display: none; }
fieldset { border: 0; margin: 0; padding: 0; display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.level { display: flex; gap: 11px; padding: 14px; border: 1px solid #c4d0e0; border-radius: var(--radius); cursor: pointer; }
.level:hover { border-color: var(--blue); }
.level:has(:checked) { border-color: var(--blue); background: var(--blue-soft); box-shadow: inset 0 0 0 1px var(--blue); }
.level input { accent-color: var(--blue); width: 18px; height: 18px; margin: 3px 0 0; flex: none; }
.level strong { display: block; color: var(--ink); line-height: 1.35; }
.level small { display: block; font-size: 14px; color: var(--muted); margin-top: 3px; }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; align-items: start; }
@media (max-width: 760px) { fieldset, .two { grid-template-columns: 1fr; } }
</style>
