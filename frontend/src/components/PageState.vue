<script setup>
import { LoaderCircle } from '@lucide/vue'

defineProps({ error: { type: String, default: '' }, retry: { type: Function, default: null } })
</script>

<template>
  <div class="state">
    <template v-if="error">
      <p>{{ error }}</p>
      <button v-if="retry" type="button" class="btn btn-line" @click="retry">Thử lại</button>
    </template>
    <p v-else class="row"><LoaderCircle class="spin" :size="20" /> Đang tải</p>
  </div>
</template>

<style scoped>
.state { display: grid; justify-items: center; gap: 16px; padding: 72px 16px; text-align: center; color: var(--muted); }
</style>
