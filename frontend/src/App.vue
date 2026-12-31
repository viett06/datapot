<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import SiteHeader from './components/SiteHeader.vue'
import StaffHeader from './components/StaffHeader.vue'
import StudentHeader from './components/StudentHeader.vue'

const route = useRoute()
const layout = computed(() => route.meta.layout ?? 'site')
</script>

<template>
  <StaffHeader v-if="layout === 'staff'" />
  <StudentHeader v-else-if="layout === 'student'" />
  <SiteHeader v-else-if="layout !== 'bare'" :compact="Boolean(route.meta.reader)" />
  <RouterView :key="route.fullPath" />
  <footer v-if="layout === 'site' && !route.meta.reader" class="foot">
    <div class="wrap row between small muted">
      <span>StudyCare, một phần của web Datapot</span>
      <span>Mọi bài đều do học viên duyệt trước khi đăng</span>
    </div>
  </footer>
</template>

<style scoped>
.foot { border-top: 1px solid var(--line); padding-block: 26px; background: #fff; }
</style>
