<script setup>
import { computed, reactive, ref } from 'vue'
import { ShieldCheck, TriangleAlert } from '@lucide/vue'
import { api } from '../api.js'
import { formatDate, REASONS } from '../lib/labels.js'
import { session } from '../session.js'
import PraiseQuote from './PraiseQuote.vue'

const props = defineProps({ item: { type: Object, required: true } })
const emit = defineEmits(['done'])
const live = computed(() => props.item.status === 'published')
const refusing = ref(false)
const refusal = reactive({ reason: 'quality', note: '' })
const busy = ref(false)
const error = ref('')

async function decide(command) {
  busy.value = true
  error.value = ''
  try {
    await api('POST', `/reviews/${props.item.id}`, { as: 'staff', body: command })
    emit('done')
  } catch (problem) {
    error.value = [problem.message, ...problem.findings.map((finding) => `“${finding.text}”: ${finding.message}`)].join(' ')
  } finally {
    busy.value = false
  }
}
const refuse = () => decide({ decision: live.value ? 'taken_down' : 'changes_requested', ...refusal })
</script>

<template>
  <article class="card">
    <component :is="live ? 'details' : 'div'" class="stack">
      <component :is="live ? 'summary' : 'header'" class="head">
        <div><h2>{{ item.version.title }}</h2>
          <p class="small muted">{{ item.student_name }}, {{ item.course_name }}<template v-if="item.company_name">, {{ item.company_name }}</template>, gửi {{ formatDate(item.submitted_at) }}</p></div>
        <span v-if="item.findings.length" class="tag tag-red"><TriangleAlert :size="14" /> Cần xem</span>
        <span v-else class="tag tag-green"><ShieldCheck :size="14" /> Đã đối chiếu</span>
      </component>
      <div class="split">
        <div class="prose"><p v-for="(paragraph, index) in item.version.body.split('\n\n')" :key="index">{{ paragraph }}</p></div>
        <aside class="stack">
          <PraiseQuote v-if="item.praise" :praise="item.praise" />
          <p v-if="item.impact" class="small"><strong>Tác động học viên xác nhận:</strong> {{ item.impact }}</p>
          <p v-if="item.confirmed_terms.length" class="small"><strong>Học viên xác nhận được phép giữ:</strong> {{ item.confirmed_terms.join(', ') }}</p>
          <div v-if="item.findings.length" class="notice notice-red small"><ul><li v-for="finding in item.findings" :key="finding.text"><strong>{{ finding.text }}</strong>: {{ finding.message }}</li></ul></div>
        </aside>
      </div>
      <p v-if="error" class="notice notice-red" role="alert">{{ error }}</p>
      <form v-if="refusing" class="stack refuse" @submit.prevent="refuse">
        <label class="field"><span>Lý do</span><select v-model="refusal.reason" class="input"><option v-for="(label, key) in REASONS" :key="key" :value="key">{{ label }}</option></select></label>
        <label class="field"><span>Lời nhắn cho học viên</span><textarea v-model="refusal.note" class="input" rows="2" required maxlength="600" placeholder="Nói rõ chỗ cần sửa để học viên sửa nhanh." /></label>
        <div class="row"><button class="btn btn-danger btn-sm" :disabled="busy">{{ live ? 'Gỡ bài' : 'Gửi yêu cầu sửa' }}</button><button type="button" class="btn btn-text btn-sm" @click="refusing = false">Hủy</button></div>
      </form>
      <div v-else class="row">
        <button v-if="!live" type="button" class="btn btn-primary btn-sm" :disabled="busy" @click="decide({ decision: 'approved' })">{{ session.staff.role === 'company' ? 'Duyệt, chuyển Marketing' : 'Duyệt và đăng' }}</button>
        <button type="button" class="btn btn-line btn-sm" :disabled="busy" @click="refusing = true">{{ live ? 'Gỡ bài' : 'Yêu cầu sửa' }}</button>
      </div>
    </component>
  </article>
</template>

<style scoped>
.head { display: flex; justify-content: space-between; align-items: flex-start; gap: 14px; }
summary { cursor: pointer; list-style: none; }
summary::-webkit-details-marker { display: none; }
summary:hover h2 { color: var(--blue); }
/* Thẻ đang gập không chừa khoảng trống của phần bị ẩn. */
details.stack { display: block; }
details[open] summary { margin-bottom: 16px; }
.split { display: grid; grid-template-columns: 1.7fr 1fr; gap: 30px; align-items: start; }
details .split, details .row, details form { margin-top: 14px; }
.refuse { max-width: 560px; }
@media (max-width: 820px) { .split { grid-template-columns: 1fr; gap: 18px; } }
</style>
