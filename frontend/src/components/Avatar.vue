<script setup>
import { computed } from 'vue'
import { initials } from '../lib/text.js'

const props = defineProps({ name: { type: String, required: true }, size: { type: Number, default: 40 } })
const TINTS = [['#dce9f8', '#1f5392'], ['#fdeec4', '#7a5000'], ['#d9f0e4', '#14613d'], ['#e8e4f7', '#4b3d92']]
// Cùng một người luôn ra cùng một màu.
const tint = computed(() => TINTS[[...props.name].reduce((sum, char) => sum + char.codePointAt(0), 0) % TINTS.length])
</script>

<template>
  <span class="avatar" aria-hidden="true" :style="{ width: `${size}px`, height: `${size}px`, fontSize: `${size * .37}px`, background: tint[0], color: tint[1] }">{{ initials(name) }}</span>
</template>

<style scoped>
.avatar { display: inline-grid; place-items: center; flex: none; border-radius: 50%; font-weight: 700; letter-spacing: -.01em; }
</style>
