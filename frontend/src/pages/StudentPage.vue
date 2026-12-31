<script setup>
import { computed, onBeforeUnmount, onMounted, provide, ref, watch } from 'vue'
import { api } from '../api.js'
import PageState from '../components/PageState.vue'
import EditStep from '../components/student/EditStep.vue'
import PostStatus from '../components/student/PostStatus.vue'
import StepRail from '../components/student/StepRail.vue'
import SubmitStep from '../components/student/SubmitStep.vue'
import ValueStep from '../components/student/ValueStep.vue'
import WishStep from '../components/student/WishStep.vue'
import WriteStep from '../components/student/WriteStep.vue'
import { createActiveTimer } from '../lib/active-time.js'
import { student } from '../session.js'

const page = ref(null)
const error = ref('')
const projectId = ref(null)
const step = ref('value')
const wish = ref(null)
const writing = ref(false)
const writtenIn = ref(0)
const timer = createActiveTimer()
let poll

const project = computed(() => page.value?.projects.find((item) => item.id === projectId.value))
const sent = computed(() => Boolean(project.value?.post && !project.value.post.can_edit))

// Mọi thao tác trả về nguyên trang mới, nên chỉ có một nguồn dữ liệu.
async function send(method, path, body) {
  page.value = await api(method, `/share${path}`, { as: 'student', body })
}
provide('student', { send, timer })

const startOf = (item) => {
  if (item.status === 'empty') return 'submit'
  if (!item.post) return 'value'
  return item.post.can_edit ? 'review' : 'publish'
}
function go(next) {
  step.value = next
  writing.value = false
  scrollTo({ top: 0 })
}
function choose(id) {
  projectId.value = id
  wish.value = null
  writtenIn.value = 0
  go(startOf(project.value))
}
async function load() {
  error.value = ''
  try {
    await send('GET', '')
    student.begin({ token: student.token, name: page.value.student_name })
    choose(projectId.value ?? page.value.current_project_id)
  } catch (problem) {
    error.value = problem.message
  }
}
const analyze = () => send('POST', `/projects/${projectId.value}/analyze`).catch((problem) => { error.value = problem.message })

function write(command) {
  wish.value = command
  writing.value = true
  scrollTo({ top: 0 })
}
function written(seconds) {
  writtenIn.value = seconds
  go('review')
}

// AI bắt đầu khi học viên thật sự mở bài, nên bài không ai xem thì không tốn lượt gọi.
watch(() => [projectId.value, project.value?.status], ([, status], [, before] = []) => {
  if (status === 'waiting') analyze()
  if (step.value === 'submit' && before && status !== before) go('value')
})
watch(sent, (now, before) => { if (before !== undefined && project.value) go(startOf(project.value)) })
// Chờ AI xong, hoặc chờ lời nhận xét giảng viên vừa ký trên lớp.
watch([page, step], () => {
  clearTimeout(poll)
  const item = project.value
  if (item?.status === 'analyzing') poll = setTimeout(refresh, 1500)
  else if (step.value === 'value' && item?.status === 'ready' && !item.praise) poll = setTimeout(refresh, 8000)
})
const refresh = () => send('GET', '').catch(() => { poll = setTimeout(refresh, 8000) })

// Chỉ đo thời gian viết và duyệt bài, đúng phần đề xuất hứa khoảng 2 phút.
const measuring = () => !document.hidden && ['write', 'review'].includes(step.value)
const track = () => { if (measuring()) timer.touch() }
const pause = () => { if (!measuring()) timer.pause() }
watch(step, pause)
onMounted(() => {
  load()
  for (const type of ['pointerdown', 'keydown', 'scroll']) addEventListener(type, track, { passive: true })
  document.addEventListener('visibilitychange', pause)
})
onBeforeUnmount(() => {
  clearTimeout(poll)
  for (const type of ['pointerdown', 'keydown', 'scroll']) removeEventListener(type, track)
  document.removeEventListener('visibilitychange', pause)
})
</script>

<template>
  <main class="wrap page">
    <PageState v-if="!project" :error="error" :retry="load" />
    <div v-else class="layout">
      <StepRail :projects="page.projects" :project="project" :step="step" :locked="writing" @choose="choose" @go="go" />
      <div class="main">
        <p v-if="error" class="notice notice-red" role="alert">{{ error }}</p>
        <SubmitStep v-if="step === 'submit'" :key="`submit-${project.id}`" :project="project" />
        <ValueStep v-else-if="step === 'value'" :key="`value-${project.id}`" :project="project" :name="page.student_name"
          @next="go(project.post ? 'review' : 'write')" @retry="analyze" @resubmit="go('submit')" />
        <WriteStep v-else-if="writing" :project="project" :command="wish" @done="written" @back="writing = false" />
        <WishStep v-else-if="step === 'write'" :key="`wish-${project.id}`" :project="project" :draft="wish" @write="write" />
        <EditStep v-else-if="step === 'review' && project.post" :key="`edit-${project.id}`" :project="project" :written-in="writtenIn" @again="go('write')" />
        <PostStatus v-else-if="project.post" :key="`post-${project.id}`" :project="project" :page="page" />
      </div>
    </div>
  </main>
</template>

<style scoped>
.layout { display: grid; grid-template-columns: 250px minmax(0, 1fr); gap: 56px; align-items: start; padding-top: 12px; }
.main { display: grid; gap: 20px; max-width: 760px; }
.main :deep(h1) { font-size: clamp(25px, 2.8vw, 32px); }
@media (max-width: 1000px) { .layout { gap: 32px; grid-template-columns: 210px minmax(0, 1fr); } }
@media (max-width: 860px) { .layout { grid-template-columns: minmax(0, 1fr); gap: 24px; padding-top: 0; } }
</style>
