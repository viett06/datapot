<script setup>
import { computed } from 'vue'
import { HOME } from '../router.js'
import { session, student } from '../session.js'
import BrandMark from './BrandMark.vue'

defineProps({ compact: Boolean })
const SITE = 'https://datapot.edu.vn'
const account = computed(() => {
  if (student.token) return { to: '/hoc-vien', label: 'Bài của tôi' }
  return session.staff ? { to: HOME[session.staff.role], label: 'Trang quản lý' } : { to: '/dang-nhap', label: 'Đăng nhập' }
})
</script>

<template>
  <header class="head">
    <div class="wrap bar">
      <RouterLink v-if="!compact" to="/cau-chuyen" class="home" aria-label="Datapot StudyCare, trang Câu chuyện học viên"><BrandMark /></RouterLink>
      <BrandMark v-else />
      <nav v-if="!compact" aria-label="Web Datapot">
        <a :href="`${SITE}/khoa-hoc`">Khoá học</a>
        <a :href="`${SITE}/dao-tao-doanh-nghiep`">Doanh nghiệp</a>
        <a :href="`${SITE}/kien-thuc`">Kiến thức</a>
        <RouterLink to="/cau-chuyen">Câu chuyện học viên</RouterLink>
      </nav>
      <RouterLink v-if="!compact" :to="account.to" class="btn btn-primary btn-sm">{{ account.label }}</RouterLink>
    </div>
  </header>
</template>

<style scoped>
.head { background: #fff; border-bottom: 1px solid var(--line); }
.bar { display: flex; align-items: center; justify-content: space-between; gap: 24px; min-height: 68px; }
.home { display: inline-flex; text-decoration: none; }
nav { display: flex; gap: 30px; margin-left: auto; margin-right: 8px; font-size: 15px; font-weight: 500; }
nav a { color: var(--text); text-decoration: none; }
nav a:hover { color: var(--blue); }
nav .router-link-active { color: var(--blue); font-weight: 600; }
@media (max-width: 860px) { nav { display: none; } }
</style>
