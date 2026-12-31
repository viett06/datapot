<script setup>
defineProps({ light: Boolean })
</script>

<template>
  <span class="brand" :class="{ light }">
    <img src="/favicon.svg" alt="" width="30" height="30">
    <span>Datapot <em>StudyCare</em></span>
  </span>
</template>

<style scoped>
.brand { display: inline-flex; align-items: center; gap: 10px; font-weight: 800; font-size: 18px; color: var(--ink); letter-spacing: -.02em; white-space: nowrap; }
em { font-style: normal; font-weight: 600; color: var(--blue); }
.light { color: #fff; }
.light em { color: var(--gold); }
</style>
