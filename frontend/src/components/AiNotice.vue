<script setup>
import { Info } from '@lucide/vue'
import { systemStatus } from '../system.js'
</script>

<template>
  <!-- Người dùng phải biết khi nội dung không phải do AI thật viết. -->
  <p v-if="systemStatus.ai === 'offline'" class="offline">
    <Info :size="16" /> Đang chạy bản mẫu, chưa nối AI. Nội dung được ghép từ các câu có sẵn trong bài.
  </p>
</template>

<style scoped>
.offline { display: flex; justify-content: center; align-items: center; gap: 8px; padding: 8px 16px; font-size: 14px; background: var(--gold-soft); color: #5f3f00; }
</style>
