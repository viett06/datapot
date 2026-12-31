<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '../api.js'
import Avatar from '../components/Avatar.vue'
import BrandMark from '../components/BrandMark.vue'
import { DEMO_STAGES, ROLE_LABELS } from '../lib/labels.js'
import { HOME } from '../router.js'
import { session, student } from '../session.js'

const TABS = {
  student: {
    label: 'Học viên', title: 'Từ bài cuối khóa đến một câu chuyện đáng đọc',
    steps: ['Mở bài đã nộp, hoặc nộp bằng link', 'AI chỉ ra điểm mạnh và tác động', 'AI viết bài, bạn chỉnh và duyệt', 'Marketing duyệt rồi đăng lên web'],
  },
  datapot: {
    label: 'Marketing, giảng viên', title: 'Mỗi bài lên web đều qua tay người thật',
    steps: ['Trợ giảng gửi link cho học viên', 'Giảng viên ký một câu nhận xét', 'Marketing duyệt bài trước khi lên web', 'Doanh nghiệp chọn mức chia sẻ của lớp'],
  },
}
const route = useRoute()
const router = useRouter()
const tab = ref(route.query.vai === 'datapot' ? 'datapot' : 'student')
const email = ref('')
const code = ref('')
const error = ref('')
const busy = ref(false)
const students = ref([])
const staff = ref([])
const demo = computed(() => tab.value === 'student'
  ? students.value.map((item) => ({ key: item.project_id, name: item.student_name, note: DEMO_STAGES[item.stage], go: () => enterStudent('/share/demo', { project_id: item.project_id }) }))
  : staff.value.map((item) => ({ key: item.id, name: item.name, note: [ROLE_LABELS[item.role], item.company_name].filter(Boolean).join(', '), go: () => enterStaff('/session/demo', { staff_id: item.id }) })))

async function guard(action) {
  busy.value = true
  error.value = ''
  try {
    await action()
  } catch (problem) {
    error.value = problem.message
  } finally {
    busy.value = false
  }
}
const enterStudent = (path, body) => guard(async () => {
  student.begin(await api('POST', path, { body }))
  await router.replace('/hoc-vien')
})
const enterStaff = (path, body) => guard(async () => {
  session.begin(await api('POST', path, { body }))
  const next = String(route.query.tiep ?? '')
  // Chỉ quay lại trang trong khu quản lý, không theo địa chỉ lạ gắn trên URL.
  await router.replace(next.startsWith('/quan-ly/') ? next : HOME[session.staff.role])
})
const login = () => tab.value === 'student'
  ? enterStudent('/session/student', { email: email.value, code: code.value })
  : enterStaff('/session', { code: code.value })

function skipIfInside() {
  if (tab.value === 'student' && student.token) router.replace('/hoc-vien')
  if (tab.value === 'datapot' && session.staff) router.replace(HOME[session.staff.role])
}
watch(tab, () => {
  code.value = error.value = student.notice = ''
  skipIfInside()
})
onMounted(async () => {
  skipIfInside()
  ;[students.value, staff.value] = await Promise.all(['/share/demo', '/session/demo'].map((path) => api('GET', path).catch(() => [])))
})
</script>

<template>
  <main class="login">
    <aside>
      <RouterLink to="/cau-chuyen" class="home" aria-label="Về trang Câu chuyện học viên"><BrandMark light /></RouterLink>
      <div class="pitch">
        <h2>{{ TABS[tab].title }}</h2>
        <ol><li v-for="(step, index) in TABS[tab].steps" :key="step"><b>{{ index + 1 }}</b>{{ step }}</li></ol>
      </div>
      <RouterLink to="/cau-chuyen" class="back">Đọc câu chuyện học viên</RouterLink>
    </aside>
    <section class="side">
      <div class="box">
        <h1>Đăng nhập</h1>
        <div class="tabs" role="tablist" aria-label="Bạn là ai">
          <button v-for="(item, key) in TABS" :key="key" type="button" role="tab" :aria-selected="tab === key" @click="tab = key">{{ item.label }}</button>
        </div>
        <form class="stack" @submit.prevent="login">
          <p v-if="student.notice && tab === 'student'" class="notice notice-gold">{{ student.notice }}</p>
          <label v-if="tab === 'student'" class="field"><span>Email đã đăng ký khóa học</span><input v-model.trim="email" class="input" type="email" autocomplete="username" required></label>
          <label class="field"><span>{{ tab === 'student' ? 'Mã đăng nhập' : 'Mã truy cập' }}</span>
            <input v-model.trim="code" class="input" :type="tab === 'student' ? 'text' : 'password'" autocomplete="current-password" required :placeholder="tab === 'student' ? 'Ví dụ: K7QM-2XPA' : ''"></label>
          <p v-if="error" class="notice notice-red" role="alert">{{ error }}</p>
          <button class="btn btn-primary btn-block" :disabled="busy">Đăng nhập</button>
          <p v-if="tab === 'student'" class="small muted">Mã nằm trong tin nhắn của trợ giảng. Bấm thẳng vào link trong tin nhắn đó thì không cần nhập.</p>
        </form>
        <section v-if="demo.length" class="demo">
          <h3>Vào nhanh để trình diễn</h3>
          <button v-for="item in demo" :key="item.key" type="button" class="account" :disabled="busy" @click="item.go">
            <Avatar :name="item.name" :size="34" /><strong>{{ item.name }}</strong><small>{{ item.note }}</small>
          </button>
        </section>
      </div>
    </section>
  </main>
</template>

<style scoped>
.login { min-height: 100vh; display: grid; grid-template-columns: minmax(0, 5fr) minmax(0, 7fr); }
aside { display: flex; flex-direction: column; justify-content: space-between; gap: 40px; padding: 36px clamp(28px, 4vw, 64px); background: var(--ink); color: #cdd7e8; }
.home { text-decoration: none; }
.pitch h2 { color: #fff; font-size: clamp(26px, 2.7vw, 36px); font-weight: 800; line-height: 1.22; max-width: 13em; }
.pitch ol { display: grid; gap: 16px; margin-top: 32px; font-size: 16.5px; }
.pitch li { display: flex; align-items: center; gap: 14px; }
.pitch b { display: grid; place-items: center; width: 30px; height: 30px; border-radius: 50%; background: rgba(244, 180, 26, .16); color: var(--gold); font-size: 14.5px; flex: none; }
.back { color: #cdd7e8; font-size: 15px; }
.side { display: grid; place-items: center; padding: 40px 24px; background: #fff; }
.box { width: min(100%, 420px); display: grid; gap: 22px; }
h1 { font-size: 30px; }
.tabs { display: grid; grid-template-columns: 1fr 1fr; padding: 4px; border-radius: 12px; background: #edf1f7; }
.tabs button { padding: 10px; border: 0; border-radius: 9px; background: none; font-weight: 600; font-size: 15px; color: var(--muted); }
.tabs [aria-selected='true'] { background: #fff; color: var(--ink); box-shadow: 0 1px 3px rgba(16, 27, 51, .14); }
.demo { display: grid; padding-top: 20px; border-top: 1px solid var(--line); }
.demo h3 { margin-bottom: 6px; font-size: 14.5px; font-weight: 600; color: var(--muted); }
.account { display: grid; grid-template-columns: auto auto 1fr; align-items: center; gap: 11px; padding: 8px 10px; margin-inline: -10px; border: 0; border-radius: var(--radius); background: none; text-align: left; }
.account:hover { background: var(--blue-soft); }
.account strong { color: var(--ink); font-weight: 600; font-size: 15px; }
.account small { text-align: right; font-size: 13.5px; color: var(--muted); }
@media (max-width: 860px) {
  .login { grid-template-columns: 1fr; grid-template-rows: auto 1fr; }
  aside { padding: 18px 20px; }
  .pitch, .back { display: none; }
  .side { place-items: start center; padding: 32px 20px 48px; }
  .tabs { grid-template-columns: 2fr 3fr; }
}
</style>
