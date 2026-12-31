<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { MonitorPlay, Plus, ScanSearch, TriangleAlert } from '@lucide/vue'
import { api } from '../api.js'
import AssistantRow from '../components/class/AssistantRow.vue'
import LecturerCard from '../components/class/LecturerCard.vue'
import NewProjectForm from '../components/class/NewProjectForm.vue'
import PageState from '../components/PageState.vue'
import { session } from '../session.js'

const id = useRoute().params.id
const isAssistant = session.staff.role === 'assistant'
const detail = ref(null)
const error = ref('')
const adding = ref(false)
const STAGES = ['Nộp bài', 'Mở link', 'Phân tích', 'Nhận xét', 'Đăng bài']
let poll

const unfinished = computed(() => detail.value.projects.filter((item) => item.status === 'waiting' || item.status === 'failed').length)
const analyzing = computed(() => detail.value.projects.filter((item) => item.status === 'analyzing').length)
// Giảng viên nhận xét được khi bài đã phân tích xong; các bài còn lại gom gọn ở cuối.
const readable = computed(() => detail.value.projects.filter((item) => item.insight))
const pending = computed(() => detail.value.projects.filter((item) => !item.insight))
const PENDING = { empty: 'Chưa nộp bài', waiting: 'Chờ học viên mở link', analyzing: 'AI đang phân tích', failed: 'Chưa phân tích được' }
const signed = computed(() => detail.value.projects.filter((item) => item.praise).length)

async function load() {
  clearTimeout(poll)
  try {
    detail.value = await api('GET', `/classes/${id}`, { as: 'staff' })
    error.value = ''
    if (analyzing.value) poll = setTimeout(load, 2000)
  } catch (problem) {
    error.value = problem.message
  }
}
async function analyze() {
  try {
    await api('POST', `/classes/${id}/analyze`, { as: 'staff' })
    await load()
  } catch (problem) {
    error.value = problem.message
  }
}
function added() {
  adding.value = false
  load()
}
onMounted(load)
onBeforeUnmount(() => clearTimeout(poll))
</script>

<template>
  <main class="wrap page">
    <PageState v-if="!detail" :error="error" :retry="load" />
    <div v-else class="stack-lg">
      <header class="stack">
        <RouterLink to="/quan-ly/lop" class="small">Tất cả lớp</RouterLink>
        <div class="row between">
          <div><h1>{{ detail.course_name }}</h1><p class="muted">{{ detail.code }}, {{ detail.company_name ?? 'lớp đại chúng' }}, giảng viên {{ detail.lecturer }}</p></div>
          <div class="row actions">
            <button v-if="isAssistant" type="button" class="btn btn-line" @click="adding = !adding"><Plus :size="18" /> Thêm học viên</button>
            <button v-if="isAssistant && (unfinished || analyzing)" type="button" class="btn btn-line" :disabled="!unfinished" title="Để giảng viên có phân tích trước khi học viên mở link" @click="analyze">
              <ScanSearch :size="18" /> {{ unfinished ? `Phân tích trước ${unfinished} bài` : `AI đang phân tích ${analyzing} bài` }}
            </button>
            <RouterLink v-if="signed" :to="`/quan-ly/lop/${id}/chieu`" class="btn btn-gold"><MonitorPlay :size="18" /> Chiếu {{ signed }} lời nhận xét</RouterLink>
          </div>
        </div>
        <p v-if="!detail.can_share" class="notice notice-gold"><TriangleAlert :size="18" /> {{ detail.share_message }}</p>
        <p v-if="error" class="notice notice-red" role="alert">{{ error }}</p>
      </header>

      <NewProjectForm v-if="adding" :class-id="id" @added="added" @cancel="adding = false" />
      <p v-if="!detail.projects.length" class="muted">Lớp chưa có học viên nào.</p>
      <div v-else-if="isAssistant" class="rows">
        <table>
          <thead><tr><th scope="col">Học viên</th><th v-for="name in STAGES" :key="name" scope="col" class="stage">{{ name }}</th><th scope="col"><span class="sr">Việc cần làm</span></th></tr></thead>
          <tbody><AssistantRow v-for="item in detail.projects" :key="item.id" :project="item" @changed="load" /></tbody>
        </table>
      </div>
      <template v-else>
        <LecturerCard v-for="item in readable" :key="item.id" :project="item" @changed="load" />
        <section v-if="pending.length" class="card stack"><h2>Chưa có gì để nhận xét</h2>
          <ul class="pending"><li v-for="item in pending" :key="item.id"><span><strong>{{ item.student_name }}</strong><small class="muted">{{ item.title }}</small></span><span class="tag tag-plain">{{ PENDING[item.status] }}</span></li></ul></section>
      </template>
    </div>
  </main>
</template>

<style scoped>
.rows { background: #fff; border: 1px solid var(--line); border-radius: var(--radius-lg); box-shadow: var(--shadow); }
table { width: 100%; border-collapse: collapse; }
th { padding: 14px 12px; font-size: 14px; font-weight: 600; color: var(--muted); text-align: left; }
th:first-child { padding-left: 22px; }
.stage { width: 88px; text-align: center; }
.pending li { display: flex; justify-content: space-between; align-items: center; gap: 16px; padding-block: 12px; }
.pending li + li { border-top: 1px solid var(--line); }
.pending strong { display: block; color: var(--ink); }
.pending small { font-size: 14px; }
@media (max-width: 860px) { thead { display: none; } }
@media (max-width: 600px) { .actions { width: 100%; } .actions .btn { flex: 1 1 100%; } }
</style>
