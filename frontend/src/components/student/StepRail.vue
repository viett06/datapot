<script setup>
import { computed } from 'vue'
import { Check } from '@lucide/vue'
import { STUDENT_STEPS } from '../../lib/labels.js'

const props = defineProps({
  projects: { type: Array, required: true }, project: { type: Object, required: true }, step: { type: String, required: true },
  locked: Boolean,
})
const emit = defineEmits(['choose', 'go'])

const STATES = { empty: 'Chưa nộp bài', waiting: 'Chờ AI phân tích', analyzing: 'AI đang phân tích', failed: 'Cần thử lại', ready: 'Chờ viết bài' }
const isSent = (item) => Boolean(item.post && !item.post.can_edit)
const stateOf = (item) => {
  if (!item.post) return STATES[item.status]
  return isSent(item) ? (item.post.status === 'published' ? 'Đã đăng' : 'Đang chờ duyệt') : 'Đang chỉnh'
}
const sent = computed(() => isSent(props.project))
// Chặng cuối tùy mức chia sẻ mà công ty của lớp đã chọn.
const LAST = { published: 'Lên trang nội bộ', company_review: 'Công ty, Marketing duyệt' }
const done = computed(() => ({
  submit: props.project.status !== 'empty', value: props.project.status === 'ready', write: Boolean(props.project.post),
  review: sent.value, publish: props.project.post?.status === 'published',
}))
const open = computed(() => ({
  submit: props.project.can_submit, value: props.project.status !== 'empty',
  write: props.project.status === 'ready' && Boolean(props.project.policy.audience) && !sent.value,
  review: Boolean(props.project.post) && !sent.value, publish: sent.value,
}))
const nameOf = (item) => (item.key === 'publish' && LAST[props.project.policy.next_status]) || item.name
const position = computed(() => STUDENT_STEPS.findIndex((item) => item.key === props.step) + 1)
</script>

<template>
  <aside class="rail">
    <nav v-if="projects.length > 1" aria-label="Bài của bạn">
      <h2>Bài của bạn</h2>
      <button v-for="item in projects" :key="item.id" type="button" class="work" :aria-current="item.id === project.id ? 'true' : undefined" :disabled="locked" @click="emit('choose', item.id)">
        <strong>{{ item.title || item.course_name }}</strong><small>{{ stateOf(item) }}</small>
      </button>
    </nav>
    <p class="now">Bước {{ position }}/{{ STUDENT_STEPS.length }}: <strong>{{ nameOf(STUDENT_STEPS[position - 1]) }}</strong></p>
    <ol aria-label="Các bước">
      <li v-for="(item, index) in STUDENT_STEPS" :key="item.key" :class="{ done: done[item.key], current: step === item.key }">
        <button type="button" :disabled="locked || !open[item.key]" :aria-current="step === item.key ? 'step' : undefined" @click="emit('go', item.key)">
          <b><Check v-if="done[item.key]" :size="15" :stroke-width="3" aria-label="xong" /><template v-else>{{ index + 1 }}</template></b><span>{{ nameOf(item) }}</span>
        </button>
      </li>
    </ol>
  </aside>
</template>

<style scoped>
.rail { display: grid; gap: 28px; align-content: start; position: sticky; top: 28px; }
nav { display: grid; gap: 8px; }
h2 { font-size: 15px; margin-bottom: 2px; }
.work { padding: 11px 14px; border: 1px solid var(--line); border-radius: var(--radius); background: #fff; text-align: left; line-height: 1.35; }
.work:hover:not(:disabled) { border-color: var(--blue); }
.work[aria-current] { border-color: var(--blue); background: var(--blue-soft); }
.work strong { display: block; color: var(--ink); font-size: 15px; font-weight: 600; }
.work small { font-size: 13.5px; color: var(--muted); }
.now { display: none; }
ol { display: grid; }
li { position: relative; padding-bottom: 18px; }
li:not(:last-child)::before { content: ''; position: absolute; left: 14px; top: 30px; bottom: 0; width: 2px; background: var(--line); }
li.done:not(:last-child)::before { background: var(--green); }
li button { display: flex; align-items: center; gap: 12px; width: 100%; padding: 0; border: 0; background: none; text-align: left; font-size: 15.5px; color: var(--muted); opacity: 1; }
li button:not(:disabled):hover span { color: var(--blue); }
li b { display: grid; place-items: center; width: 30px; height: 30px; border-radius: 50%; border: 2px solid var(--line); background: #fff; font-size: 14px; flex: none; }
.done b { border-color: var(--green); background: var(--green); color: #fff; }
.done button { color: var(--text); }
.current button { color: var(--ink); font-weight: 700; }
.current b { border-color: var(--blue); background: var(--blue); color: #fff; }
@media (max-width: 860px) {
  .rail { position: static; gap: 14px; }
  .now { display: block; font-size: 15px; }
  .now strong { color: var(--ink); }
  nav { grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); }
  nav h2 { display: none; }
  ol { grid-template-columns: repeat(5, 1fr); gap: 6px; }
  li { padding: 0; }
  li::before { display: none; }
  li button { height: 6px; border-radius: 3px; background: var(--line); }
  li button span, li b { display: none; }
  .done button { background: var(--green); }
  .current button { background: var(--blue); }
}
</style>
