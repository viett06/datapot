<script setup>
defineProps({ praise: { type: Object, required: true } })
</script>

<template>
  <figure class="praise">
    <blockquote>“{{ praise.text }}”</blockquote>
    <figcaption>{{ praise.lecturer }}, giảng viên</figcaption>
  </figure>
</template>
