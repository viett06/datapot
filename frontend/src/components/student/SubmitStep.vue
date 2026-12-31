<script setup>
import { inject, reactive, ref, watch } from 'vue'
import { LoaderCircle } from '@lucide/vue'
import { emptyWork, workForm } from '../../lib/work.js'
import WorkInput from '../WorkInput.vue'

const props = defineProps({ project: { type: Object, required: true } })
const { send } = inject('student')
const title = ref(props.project.title)
const works = reactive({ closing: emptyWork(), opening: emptyWork() })
const busy = ref(false)
const error = ref('')
watch([title, works], () => { error.value = '' })

async function submit() {
  busy.value = true
  error.value = ''
  try {
    await send('POST', `/projects/${props.project.id}/work`, workForm({ title: title.value.trim() }, works))
  } catch (problem) {
    error.value = problem.message
    busy.value = false
  }
}
</script>

<template>
  <form class="stack-lg" @submit.prevent="submit">
    <header class="stack">
      <h1>{{ project.title ? 'Nộp lại bài cuối khóa' : 'Nộp bài cuối khóa' }}</h1>
      <p>{{ project.course_name }}. Nộp xong, AI đọc bài ngay để tìm điểm mạnh và tác động.</p>
    </header>
    <div class="card stack-lg">
      <label class="field"><span>Tên bài</span><input v-model="title" class="input" required maxlength="200" placeholder="Ví dụ: Báo cáo lãi gộp chuỗi quán cà phê"></label>
      <WorkInput v-model="works.closing" label="Bài cuối khóa" required />
      <WorkInput v-if="!project.has_opening" v-model="works.opening" label="Bài đầu khóa (không bắt buộc)" note="Có bài này, AI mới so được bạn đã tiến bộ ra sao." />
      <p v-if="error" class="notice notice-red" role="alert">{{ error }}</p>
      <button class="btn btn-gold btn-block" :disabled="busy"><LoaderCircle v-if="busy" class="spin" :size="18" /> {{ busy ? 'Đang đọc bài' : 'Nộp bài và để AI phân tích' }}</button>
    </div>
  </form>
</template>
