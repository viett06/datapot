<script setup>
import { ref } from 'vue'
import { PenLine } from '@lucide/vue'
import { api } from '../../api.js'
import JourneyStrip from '../JourneyStrip.vue'
import PraiseQuote from '../PraiseQuote.vue'

const props = defineProps({ project: { type: Object, required: true } })
const emit = defineEmits(['changed'])
const text = ref(props.project.praise?.text ?? '')
const editing = ref(false)
const busy = ref(false)
const error = ref('')

async function sign() {
  busy.value = true
  error.value = ''
  try {
    await api('PUT', `/projects/${props.project.id}/praise`, { as: 'staff', body: { text: text.value } })
    editing.value = false
    emit('changed')
  } catch (problem) {
    error.value = [problem.message, ...problem.findings.map((item) => `“${item.text}”: ${item.message}`)].join(' ')
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <article class="card stack">
    <header class="row between"><div><h2>{{ project.student_name }}</h2><p class="muted small">{{ project.title }}</p></div>
      <span v-if="project.praise" class="tag tag-green">Đã ký</span></header>
    <div class="split">
      <div class="stack">
        <JourneyStrip :before="project.insight.progress_before" :after="project.insight.progress_after" />
        <ul class="points">
          <li v-if="project.insight.impact"><b>Tác động:</b> {{ project.insight.impact }}</li>
          <li v-for="item in project.insight.strengths" :key="item.evidence" :title="item.evidence">{{ item.text }}</li>
        </ul>
      </div>
      <div v-if="project.praise && !editing" class="stack">
        <PraiseQuote :praise="project.praise" />
        <div><button type="button" class="btn btn-text btn-sm" @click="editing = true"><PenLine :size="15" /> Sửa lời nhận xét</button></div>
      </div>
      <form v-else class="stack" @submit.prevent="sign">
        <label class="field"><span>Một câu nhận xét của bạn</span>
          <textarea v-model="text" class="input" rows="3" required minlength="5" maxlength="300" placeholder="Nói đúng một điều em làm tốt. Ví dụ: Em tách giá vốn rất rõ." />
        </label>
        <p class="small muted">Câu này được đọc trước lớp và hiện kèm bài, cùng tên bạn, nếu học viên đăng.</p>
        <p v-if="error" class="notice notice-red" role="alert">{{ error }}</p>
        <div class="row"><button class="btn btn-primary btn-sm" :disabled="busy">Ký nhận xét</button><button v-if="editing" type="button" class="btn btn-text btn-sm" @click="editing = false">Hủy</button></div>
      </form>
    </div>
  </article>
</template>

<style scoped>
.split { display: grid; grid-template-columns: 1.25fr 1fr; gap: 26px; align-items: start; }
.points { display: grid; gap: 8px; }
.points li { padding-left: 14px; border-left: 3px solid var(--gold); font-size: 15px; }
.points b { color: var(--ink); }
@media (max-width: 860px) { .split { grid-template-columns: 1fr; } }
</style>
