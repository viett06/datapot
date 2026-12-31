<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { Plus } from '@lucide/vue'
import { api } from '../api.js'
import PageState from '../components/PageState.vue'
import { formatDate, LEVELS } from '../lib/labels.js'
import { session } from '../session.js'

const router = useRouter()
const classes = ref(null)
const options = ref({ lecturers: [], companies: [] })
const adding = ref(false)
const error = ref('')
const formError = ref('')
const form = reactive({ code: '', course_name: '', ends_on: '', lecturer_id: '', company_id: '' })
const isAssistant = session.staff.role === 'assistant'

async function load() {
  error.value = ''
  try {
    classes.value = await api('GET', '/classes', { as: 'staff' })
    if (isAssistant) options.value = await api('GET', '/classes/options', { as: 'staff' })
  } catch (problem) {
    error.value = problem.message
  }
}
async function create() {
  formError.value = ''
  try {
    const created = await api('POST', '/classes', { as: 'staff', body: { ...form, company_id: form.company_id || null } })
    router.push(`/quan-ly/lop/${created.id}`)
  } catch (problem) {
    formError.value = problem.message
  }
}
onMounted(load)
</script>

<template>
  <main class="wrap page stack-lg">
    <header class="row between">
      <h1>Lớp của bạn</h1>
      <button v-if="isAssistant" type="button" class="btn btn-primary" @click="adding = !adding"><Plus :size="18" /> Tạo lớp</button>
    </header>
    <form v-if="adding" class="card form" @submit.prevent="create">
      <label class="field"><span>Mã lớp</span><input v-model="form.code" class="input" required maxlength="40" placeholder="PBI-K29"></label>
      <label class="field"><span>Tên khóa học</span><input v-model="form.course_name" class="input" required maxlength="160"></label>
      <label class="field"><span>Buổi cuối khóa</span><input v-model="form.ends_on" class="input" type="date" required></label>
      <label class="field"><span>Giảng viên</span><select v-model="form.lecturer_id" class="input" required><option value="" disabled>Chọn giảng viên</option><option v-for="item in options.lecturers" :key="item.id" :value="item.id">{{ item.name }}</option></select></label>
      <label class="field"><span>Doanh nghiệp</span><select v-model="form.company_id" class="input"><option value="">Lớp đại chúng</option><option v-for="item in options.companies" :key="item.id" :value="item.id">{{ item.name }}</option></select></label>
      <div class="row end"><button class="btn btn-primary">Tạo lớp</button><button type="button" class="btn btn-text" @click="adding = false">Hủy</button></div>
      <p v-if="formError" class="notice notice-red wide" role="alert">{{ formError }}</p>
    </form>
    <PageState v-if="!classes" :error="error" :retry="load" />
    <p v-else-if="!classes.length" class="muted">Bạn chưa được phân vào lớp nào.</p>
    <ul v-else class="list">
      <li v-for="item in classes" :key="item.id">
        <RouterLink :to="`/quan-ly/lop/${item.id}`" class="card item">
          <span><strong>{{ item.course_name }}</strong><small class="muted">{{ item.code }}, buổi cuối {{ formatDate(item.ends_on) }}</small></span>
          <span v-if="item.company_name" class="company">{{ item.company_name }}<small :class="item.share_level ? 'muted' : 'wait'">{{ item.share_level ? LEVELS[item.share_level].name : 'Chưa chọn mức chia sẻ' }}</small></span>
          <span v-else class="company muted">Lớp đại chúng</span>
          <span class="count"><b>{{ item.published }}</b>/{{ item.students }} đã đăng</span>
        </RouterLink>
      </li>
    </ul>
  </main>
</template>

<style scoped>
.form { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; align-items: end; }
.wide { grid-column: 1 / -1; }
.list { display: grid; gap: 12px; }
.item { display: grid; grid-template-columns: 2fr 1.5fr auto; gap: 18px; align-items: center; color: inherit; text-decoration: none; padding: 18px 22px; }
.item:hover { border-color: var(--blue); }
.item strong { color: var(--ink); font-size: 17px; }
.item small { display: block; font-size: 14px; }
.wait { color: var(--gold-dark); font-weight: 600; }
.count { font-variant-numeric: tabular-nums; color: var(--muted); }
.count b { color: var(--ink); font-size: 20px; }
@media (max-width: 700px) { .item { grid-template-columns: 1fr; gap: 8px; } }
</style>
