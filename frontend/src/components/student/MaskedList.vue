<script setup>
import { ShieldCheck } from '@lucide/vue'

defineProps({ items: { type: Array, required: true } })
</script>

<template>
  <section>
    <h3><ShieldCheck :size="19" /> {{ items.length ? `Đã che ${items.length} thông tin riêng trước khi gửi cho AI` : 'Không thấy thông tin riêng cần che trong bài' }}</h3>
    <ul v-if="items.length"><li v-for="item in items" :key="item.original"><s>{{ item.original }}</s><span>{{ item.placeholder }}</span></li></ul>
  </section>
</template>

<style scoped>
h3 { display: flex; align-items: center; gap: 10px; }
h3 svg { color: var(--green); }
ul { display: grid; gap: 7px; margin: 12px 0 0 29px; }
li { display: flex; flex-wrap: wrap; gap: 2px 12px; font-size: 15px; }
s { color: var(--muted); }
span { color: var(--blue-dark); font-weight: 600; }
</style>
