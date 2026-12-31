<script setup>
import { LogOut } from '@lucide/vue'
import { student } from '../session.js'
import AiNotice from './AiNotice.vue'
import Avatar from './Avatar.vue'
import BrandMark from './BrandMark.vue'
</script>

<template>
  <header class="head">
    <div class="wrap bar">
      <RouterLink to="/cau-chuyen" class="home" aria-label="Trang Câu chuyện học viên"><BrandMark /></RouterLink>
      <div class="who">
        <template v-if="student.name"><Avatar :name="student.name" :size="34" /><strong>{{ student.name }}</strong></template>
        <button type="button" class="btn btn-line btn-sm" @click="student.end()"><LogOut :size="16" /> <span>Đăng xuất</span></button>
      </div>
    </div>
  </header>
  <AiNotice />
</template>

<style scoped>
.head { background: #fff; border-bottom: 1px solid var(--line); }
.bar { display: flex; align-items: center; justify-content: space-between; gap: 16px; min-height: 68px; }
.home { display: inline-flex; text-decoration: none; }
.who { display: flex; align-items: center; gap: 10px; }
.who strong { color: var(--ink); font-size: 15px; font-weight: 600; margin-right: 8px; }
@media (max-width: 640px) { .who strong, .who button span { display: none; } }
</style>
