<script setup>
import { ArrowRight } from '@lucide/vue'

defineProps({ before: { type: String, default: '' }, after: { type: String, required: true } })
</script>

<template>
  <div v-if="before" class="journey">
    <div><small>Đầu khóa</small><strong>{{ before }}</strong></div>
    <ArrowRight :size="24" aria-label="tới" />
    <div><small>Cuối khóa</small><strong>{{ after }}</strong></div>
  </div>
</template>
