<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../api.js'
import PageState from '../components/PageState.vue'
import { systemStatus } from '../system.js'

const percent = (value) => `${value.toLocaleString('vi-VN')}%`
const ROWS = {
  feels_valuable: { name: 'Thấy bài mình có giá trị', before: 'Chưa đo', format: percent, sample: (n) => `${n} học viên đã trả lời` },
  students_sharing: { name: 'Học viên đăng bài', before: '0,4%', format: percent, sample: (n) => `trên ${n} học viên của các lớp` },
  self_posted: { name: 'Bài tự đăng, không cần nhắc', before: 'Chưa có', format: percent, sample: (n) => `${n} bài đang đăng` },
  minutes_spent: { name: 'Thời gian học viên bỏ ra', before: '90 phút', format: (value) => `${value.toLocaleString('vi-VN')} phút`, sample: (n) => `trung vị của ${n} bài`, lower: true },
  data_leaks: { name: 'Lộ dữ liệu công ty', before: 'Chưa đo', format: (value) => `${value} trường hợp`, sample: () => 'bài đã đăng bị gỡ vì lộ dữ liệu', lower: true },
}
const metrics = ref(null)
const error = ref('')

const reached = (item) => ROWS[item.key].lower ? item.value <= item.target : item.value >= item.target
async function load() {
  error.value = ''
  try {
    metrics.value = (await api('GET', '/metrics', { as: 'staff' })).metrics
  } catch (problem) {
    error.value = problem.message
  }
}
onMounted(load)
</script>

<template>
  <main class="wrap page">
    <PageState v-if="!metrics" :error="error" :retry="load" />
    <div v-else class="stack-lg">
      <header><h1>Kết quả so với mục tiêu 12 tuần</h1><p class="muted lead">Tính từ dữ liệu đang có trong hệ thống<template v-if="systemStatus.demo">, gồm cả dữ liệu mẫu để trình diễn</template>.</p></header>
      <div class="card table">
        <table>
          <thead><tr><th>Chỉ số</th><th>Trước StudyCare</th><th>Hiện tại</th><th>Mục tiêu</th><th></th></tr></thead>
          <tbody><tr v-for="item in metrics" :key="item.key">
            <th scope="row">{{ ROWS[item.key].name }}</th><td>{{ ROWS[item.key].before }}</td>
            <td><strong>{{ item.value === null ? 'Chưa có dữ liệu' : ROWS[item.key].format(item.value) }}</strong><small class="muted">{{ ROWS[item.key].sample(item.sample) }}</small></td>
            <td>{{ ROWS[item.key].format(item.target) }}</td>
            <td><span v-if="item.value !== null" class="tag" :class="reached(item) ? 'tag-green' : 'tag-gold'">{{ reached(item) ? 'Đạt' : 'Chưa đạt' }}</span></td>
          </tr></tbody>
        </table>
      </div>
    </div>
  </main>
</template>

<style scoped>
.lead { margin-top: 8px; }
.table { padding: 0; overflow-x: auto; }
table { width: 100%; border-collapse: collapse; min-width: 640px; }
th, td { padding: 15px 20px; text-align: left; vertical-align: top; font-variant-numeric: tabular-nums; }
thead th { font-size: 14px; color: var(--muted); font-weight: 600; }
tbody tr { border-top: 1px solid var(--line); }
tbody th { color: var(--ink); font-weight: 600; }
td strong { color: var(--ink); font-size: 18px; display: block; }
td small { font-size: 14px; }
</style>
