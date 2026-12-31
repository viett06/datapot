<script setup>
import { reactive, ref } from 'vue'
import { api } from '../../api.js'
import { emptyWork, workForm } from '../../lib/work.js'
import WorkInput from '../WorkInput.vue'

const props = defineProps({ classId: { type: String, required: true } })
const emit = defineEmits(['added', 'cancel'])
const form = reactive({ full_name: '', email: '', title: '' })
const works = reactive({ closing: emptyWork(), opening: emptyWork() })
const busy = ref(false)
const error = ref('')

async function add() {
  busy.value = true
  error.value = ''
  try {
    await api('POST', `/classes/${props.classId}/projects`, { as: 'staff', body: workForm(form, works) })
    emit('added')
  } catch (problem) {
    error.value = problem.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <form class="card stack-lg" @submit.prevent="add">
    <header><h2>Thêm học viên</h2><p class="muted">Có bài thì đưa vào luôn. Để trống thì học viên tự nộp khi mở link.</p></header>
    <div class="grid three">
      <label class="field"><span>Họ tên</span><input v-model="form.full_name" class="input" required maxlength="160"></label>
      <label class="field"><span>Email</span><input v-model="form.email" class="input" type="email" required maxlength="254"></label>
      <label class="field"><span>Tên bài (nếu có)</span><input v-model="form.title" class="input" maxlength="200"></label>
    </div>
    <div class="grid two">
      <WorkInput v-model="works.opening" label="Bài đầu khóa" />
      <WorkInput v-model="works.closing" label="Bài cuối khóa" />
    </div>
    <p v-if="error" class="notice notice-red" role="alert">{{ error }}</p>
    <div class="row"><button class="btn btn-primary" :disabled="busy">{{ busy ? 'Đang đọc bài' : 'Thêm học viên' }}</button><button type="button" class="btn btn-text" @click="emit('cancel')">Hủy</button></div>
  </form>
</template>

<style scoped>
.grid { display: grid; gap: 20px; }
.three { grid-template-columns: repeat(3, 1fr); }
.two { grid-template-columns: 1fr 1fr; gap: 32px; align-items: start; }
@media (max-width: 760px) { .three, .two { grid-template-columns: 1fr; } }
</style>
