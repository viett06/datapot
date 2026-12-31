<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../api.js'
import PageState from '../components/PageState.vue'
import ReviewCard from '../components/ReviewCard.vue'
import { session } from '../session.js'

const queue = ref(null)
const error = ref('')
const isCompany = session.staff.role === 'company'

async function load() {
  try {
    queue.value = await api('GET', '/reviews', { as: 'staff' })
    error.value = ''
  } catch (problem) {
    error.value = problem.message
  }
}
onMounted(load)
</script>

<template>
  <main class="wrap page">
    <PageState v-if="!queue" :error="error" :retry="load" />
    <div v-else class="stack-lg">
      <header><h1>{{ queue.waiting.length ? `${queue.waiting.length} bài chờ duyệt` : 'Không còn bài nào chờ duyệt' }}</h1>
        <p class="muted lead">{{ isCompany ? 'Bài bạn duyệt sẽ chuyển tới Marketing Datapot trước khi lên web.' : 'Học viên đã đồng ý đăng. Hệ thống đã đối chiếu dữ liệu, bạn đọc lại nội dung lần cuối.' }}</p></header>
      <ReviewCard v-for="item in queue.waiting" :key="item.id" :item="item" @done="load" />
      <section v-if="queue.published.length" class="stack"><h2>Đang hiển thị</h2>
        <ReviewCard v-for="item in queue.published" :key="item.id" :item="item" @done="load" /></section>
    </div>
  </main>
</template>

<style scoped>
.lead { margin-top: 8px; }
</style>
