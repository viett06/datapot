<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { LogOut } from '@lucide/vue'
import { ROLE_LABELS } from '../lib/labels.js'
import { session } from '../session.js'
import AiNotice from './AiNotice.vue'
import BrandMark from './BrandMark.vue'

const route = useRoute()
const MENUS = {
  assistant: [['/quan-ly/lop', 'Lớp học'], ['/quan-ly/ket-qua', 'Kết quả']],
  lecturer: [['/quan-ly/lop', 'Lớp học']],
  marketing: [['/quan-ly/duyet', 'Duyệt bài'], ['/quan-ly/ket-qua', 'Kết quả']],
  company: [['/quan-ly/cong-ty', 'Mức chia sẻ'], ['/quan-ly/duyet', 'Duyệt bài']],
}
const menu = computed(() => MENUS[session.staff?.role] ?? [])
</script>

<template>
  <header class="head">
    <div class="wrap row between">
      <BrandMark light />
      <nav class="row" aria-label="Quản lý">
        <RouterLink v-for="[to, label] in menu" :key="to" :to="to" :class="{ now: route.path.startsWith(to) }">{{ label }}</RouterLink>
      </nav>
      <div v-if="session.staff" class="who">
        <span><strong>{{ session.staff.name }}</strong><small>{{ ROLE_LABELS[session.staff.role] }}<template v-if="session.staff.company_name">, {{ session.staff.company_name }}</template></small></span>
        <button type="button" title="Đăng xuất" aria-label="Đăng xuất" @click="session.end()"><LogOut :size="18" /></button>
      </div>
    </div>
  </header>
  <AiNotice class="wrap-notice" />
</template>

<style scoped>
.head { background: var(--ink); color: #fff; }
.wrap { min-height: 64px; padding-block: 8px; }
nav { gap: 6px; margin-right: auto; margin-left: 20px; }
nav a { padding: 8px 14px; border-radius: 8px; color: #cfd8e8; text-decoration: none; font-weight: 500; font-size: 15px; }
nav a:hover { color: #fff; }
nav .now { background: rgba(255, 255, 255, .13); color: #fff; }
.who { display: flex; align-items: center; gap: 12px; }
.who span { text-align: right; line-height: 1.25; }
.who strong { display: block; font-size: 14.5px; font-weight: 600; }
.who small { color: #b4c0d6; font-size: 13px; }
.who button { display: grid; place-items: center; width: 40px; height: 40px; border: 0; border-radius: 8px; background: rgba(255, 255, 255, .1); }
.who button:hover { background: rgba(255, 255, 255, .2); }
@media (max-width: 700px) { nav { order: 3; width: 100%; margin: 0; } }
@media (max-width: 480px) { .who span { display: none; } }
</style>
