<script setup>
import { computed, inject, ref } from 'vue'
import { Check, LoaderCircle, Lock, Pencil, PenLine } from '@lucide/vue'
import { givenName } from '../../lib/text.js'
import JourneyStrip from '../JourneyStrip.vue'
import PraiseQuote from '../PraiseQuote.vue'
import MaskedList from './MaskedList.vue'

const props = defineProps({ project: { type: Object, required: true }, name: { type: String, required: true } })
const emit = defineEmits(['next', 'retry', 'resubmit'])
const { send } = inject('student')

const insight = computed(() => props.project.insight)
const sent = computed(() => Boolean(props.project.post && !props.project.post.can_edit))
const editing = ref(false)
const impact = ref(insight.value?.impact ?? '')
const error = ref('')
const busy = ref(false)

async function run(action) {
  busy.value = true
  error.value = ''
  try {
    await action()
  } catch (problem) {
    error.value = [problem.message, ...problem.findings.map((item) => `“${item.text}”: ${item.message}`)].join(' ')
  } finally {
    busy.value = false
  }
}
function edit() {
  impact.value = insight.value.impact
  editing.value = true
}
const answerImpact = (status) => run(async () => {
  const text = editing.value ? impact.value : insight.value.impact
  await send('PUT', `/projects/${props.project.id}/impact`, status === 'confirmed' ? { status, text } : { status })
  editing.value = false
})
const answerValue = (feels) => run(() => send('PUT', `/projects/${props.project.id}/value`, { feels_valuable: feels }))
</script>

<template>
  <div v-if="project.status === 'failed'" class="stack-lg">
    <header class="stack"><h1>AI chưa phân tích được bài này</h1><p>Có thể kết nối bị gián đoạn, hoặc bài có quá ít mô tả bằng chữ.</p></header>
    <div class="row"><button type="button" class="btn btn-gold" @click="emit('retry')">Thử lại</button>
      <button v-if="project.can_submit" type="button" class="btn btn-line" @click="emit('resubmit')">Nộp lại bài khác</button></div>
  </div>

  <div v-else-if="!insight" class="stack-lg">
    <header class="stack"><h1>AI đang đọc bài của {{ givenName(name) }}</h1><p>{{ project.title }}, {{ project.course_name }}</p></header>
    <div class="card stack-lg" role="status">
      <h3 class="wait"><LoaderCircle class="spin" :size="20" /> {{ project.has_opening ? 'So bài đầu khóa với bài cuối khóa' : 'Tìm điểm mạnh và tác động trong bài' }}</h3>
      <MaskedList :items="project.masked" />
    </div>
  </div>

  <div v-else class="stack-lg">
    <header class="stack">
      <h1>{{ givenName(name) }}, đây là điều bài của bạn đã làm được</h1>
      <p>{{ project.title }}, {{ project.course_name }}</p>
    </header>

    <PraiseQuote v-if="project.praise" :praise="project.praise" />
    <p v-else class="pending"><PenLine :size="18" /> Lời nhận xét của giảng viên {{ project.lecturer }} sẽ hiện ở đây ngay khi được ký. Bạn vẫn đi tiếp được.</p>
    <JourneyStrip :before="insight.progress_before" :after="insight.progress_after" />

    <div class="pair">
      <section class="card stack">
        <h2>Điểm mạnh</h2>
        <ul class="stack">
          <li v-for="item in insight.strengths" :key="item.evidence" class="strength">
            <p>{{ item.text }}</p>
            <details v-if="item.text !== item.evidence"><summary>Xem đoạn trong bài</summary><q>{{ item.evidence }}</q></details>
          </li>
        </ul>
      </section>

      <section class="card stack">
        <h2>Tác động</h2>
        <template v-if="editing || (!insight.impact && insight.impact_status !== 'removed')">
          <label class="field"><span>Bài này giúp được gì cho công việc thật?</span>
            <textarea v-model="impact" class="input" rows="3" maxlength="300" placeholder="Ví dụ: Bớt 3 giờ tổng hợp mỗi tuần" />
          </label>
          <div class="row">
            <button type="button" class="btn btn-primary btn-sm" :disabled="busy || impact.trim().length < 5" @click="editing = true; answerImpact('confirmed')">Lưu và xác nhận</button>
            <button type="button" class="btn btn-text btn-sm" :disabled="busy" @click="answerImpact('removed')">Bỏ qua</button>
          </div>
        </template>
        <template v-else-if="insight.impact_status === 'removed'">
          <p class="muted">Bài sẽ không nhắc tới tác động.</p>
          <div v-if="!sent"><button type="button" class="btn btn-text btn-sm" @click="edit">Thêm lại</button></div>
        </template>
        <template v-else>
          <p class="impact">{{ insight.impact }}</p>
          <p v-if="insight.impact_status === 'confirmed'" class="row small done"><Check :size="17" /> Bạn đã xác nhận
            <button v-if="!sent" type="button" class="btn btn-text btn-sm" @click="edit">Sửa</button></p>
          <template v-else>
            <p class="small muted">Đúng với thực tế thì mới được đưa vào bài.</p>
            <div class="row">
              <button type="button" class="btn btn-primary btn-sm" :disabled="busy" @click="answerImpact('confirmed')"><Check :size="17" /> Đúng vậy</button>
              <button type="button" class="btn btn-line btn-sm" :disabled="busy" @click="edit"><Pencil :size="15" /> Sửa</button>
              <button type="button" class="btn btn-text btn-sm" :disabled="busy" @click="answerImpact('removed')">Bỏ đi</button>
            </div>
          </template>
        </template>
      </section>
    </div>
    <p v-if="error" class="notice notice-red" role="alert">{{ error }}</p>

    <section class="ask">
      <p><strong>Bạn có thấy bài của mình có giá trị không?</strong></p>
      <div class="row" role="group" aria-label="Bài của mình có giá trị">
        <button v-for="[value, label] in [[true, 'Có'], [false, 'Chưa rõ']]" :key="label" type="button" class="btn btn-sm"
          :class="insight.feels_valuable === value ? 'btn-primary' : 'btn-line'" :aria-pressed="insight.feels_valuable === value"
          :disabled="busy" @click="answerValue(value)">{{ label }}</button>
      </div>
    </section>

    <template v-if="!sent">
      <div v-if="project.policy.audience" class="row">
        <button type="button" class="btn btn-gold big" @click="emit('next')">{{ project.post ? 'Xem tiếp bài AI viết' : 'Để AI viết bài chia sẻ' }}</button>
        <button v-if="project.can_submit" type="button" class="btn btn-text" @click="emit('resubmit')">Nộp lại bài khác</button>
      </div>
      <p v-else class="notice"><Lock :size="18" /> {{ project.policy.message }}</p>
    </template>
  </div>
</template>

<style scoped>
.wait { display: flex; align-items: center; gap: 10px; }
.wait svg { color: var(--blue); }
.pending { display: flex; gap: 12px; padding: 16px 18px; border: 1.5px dashed var(--gold-line); border-radius: var(--radius-lg); color: var(--gold-dark); font-size: 15px; }
.pending svg { margin-top: 2px; }
.pair { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
.impact { font-size: 20px; font-weight: 700; color: var(--ink); line-height: 1.4; }
.done { color: var(--green); font-weight: 600; gap: 6px; }
.strength { padding-left: 14px; border-left: 3px solid var(--gold); }
.strength p { color: var(--ink); font-size: 15.5px; }
summary { font-size: 14px; color: var(--blue); cursor: pointer; padding-block: 4px; }
q { display: block; font-size: 14.5px; color: var(--muted); }
.ask { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; padding-block: 16px; border-block: 1px solid var(--line); }
.big { min-height: 50px; padding-inline: 28px; }
@media (max-width: 760px) { .pair { grid-template-columns: 1fr; } .big, .big + .btn { width: 100%; } }
</style>
