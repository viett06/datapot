<script setup>
import { inject, onBeforeUnmount, onMounted, ref } from 'vue'
import { LoaderCircle } from '@lucide/vue'
import { CHANNELS } from '../../lib/labels.js'
import MaskedList from './MaskedList.vue'

const props = defineProps({ project: { type: Object, required: true }, command: { type: Object, required: true } })
const emit = defineEmits(['done', 'back'])
const { send, timer } = inject('student')

const seconds = ref(0)
const error = ref('')
let ticking
let left = false

async function run() {
  const started = performance.now()
  error.value = ''
  seconds.value = 0
  ticking = setInterval(() => {
    seconds.value = Math.floor((performance.now() - started) / 1000)
    timer.touch() // chờ AI cũng là thời gian học viên bỏ ra
  }, 1000)
  try {
    await send('POST', `/projects/${props.project.id}/post`, props.command)
    if (!left) emit('done', Math.max(1, Math.round((performance.now() - started) / 1000)))
  } catch (problem) {
    error.value = problem.message
  } finally {
    clearInterval(ticking)
  }
}
onMounted(run)
onBeforeUnmount(() => { left = true; clearInterval(ticking) })
</script>

<template>
  <div class="stack-lg">
    <header class="stack">
      <h1>{{ error ? 'AI chưa viết được bài' : 'AI đang viết bài cho bạn' }}</h1>
      <p v-if="!error">Viết xong, mọi con số được đối chiếu với bài gốc trước khi bạn xem.</p>
    </header>
    <template v-if="error">
      <p class="notice notice-red" role="alert">{{ error }}</p>
      <div class="row"><button type="button" class="btn btn-gold" @click="run">Thử lại</button><button type="button" class="btn btn-line" @click="emit('back')">Sửa ý muốn</button></div>
    </template>
    <div v-else class="card stack-lg">
      <section role="status">
        <h3><LoaderCircle class="spin" :size="20" /> Đang viết {{ project.channels.length }} bản<small v-if="seconds" aria-hidden="true">{{ seconds }} giây</small></h3>
        <ul class="channels"><li v-for="channel in project.channels" :key="channel" class="tag">{{ CHANNELS[channel] }}</li></ul>
      </section>
      <MaskedList :items="project.masked" />
    </div>
  </div>
</template>

<style scoped>
h3 { display: flex; align-items: center; gap: 10px; }
h3 svg { color: var(--blue); }
h3 small { margin-left: auto; font-size: 15px; font-weight: 500; color: var(--muted); font-variant-numeric: tabular-nums; }
.channels { display: flex; flex-wrap: wrap; gap: 8px; margin: 12px 0 0 30px; }
</style>
