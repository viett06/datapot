<script setup>
import { ArrowDown, Bookmark } from '@lucide/vue'
import Avatar from './Avatar.vue'

defineProps({ story: { type: Object, required: true }, to: { type: [String, Object], required: true } })
</script>

<template>
  <RouterLink :to="to" class="featured">
    <div class="text">
      <h2>{{ story.title }}</h2>
      <p>{{ story.excerpt }}</p>
      <footer>
        <Avatar :name="story.student_name" :size="42" />
        <span><strong>{{ story.student_name }}</strong><small>{{ story.course_name }}</small></span>
        <span v-if="story.saves" class="saves"><Bookmark :size="16" aria-hidden="true" /> {{ story.saves }}<span class="unit">&nbsp;người lưu</span></span>
      </footer>
    </div>
    <div class="change">
      <template v-if="story.progress_before">
        <p><small>Đầu khóa</small>{{ story.progress_before }}</p>
        <ArrowDown :size="22" aria-hidden="true" />
      </template>
      <p><small>Cuối khóa</small>{{ story.progress_after }}</p>
      <p v-if="story.impact" class="impact">{{ story.impact }}</p>
    </div>
  </RouterLink>
</template>

<style scoped>
.featured { display: grid; grid-template-columns: 1.35fr 1fr; border: 1px solid var(--line); border-radius: 20px; background: #fff; color: inherit; text-decoration: none; overflow: hidden; box-shadow: 0 2px 4px rgba(16, 27, 51, .06), 0 18px 44px rgba(16, 27, 51, .13); }
.featured:hover h2 { color: var(--blue); }
.text { display: flex; flex-direction: column; gap: 16px; padding: 36px 38px; }
h2 { font-size: clamp(22px, 2.6vw, 30px); font-weight: 800; line-height: 1.25; }
.text > p { font-size: 17px; }
footer { display: flex; align-items: center; gap: 12px; margin-top: auto; padding-top: 12px; line-height: 1.35; }
footer strong { display: block; color: var(--ink); }
footer small { font-size: 14px; color: var(--muted); }
.saves { display: inline-flex; align-items: center; margin-left: auto; white-space: nowrap; font-size: 14.5px; color: var(--muted); }
.change { display: grid; align-content: center; gap: 12px; padding: 32px 34px; background: var(--blue-soft); color: var(--ink); font-weight: 600; line-height: 1.45; }
.change small { display: block; font-size: 13.5px; font-weight: 500; color: var(--muted); }
.change svg { color: var(--blue); }
.impact { margin-top: 6px; padding-top: 18px; border-top: 1px solid #c9dcf1; font-size: 19px; font-weight: 700; }
@media (max-width: 800px) { .featured { grid-template-columns: 1fr; } .text { padding: 24px 20px; } .change { padding: 22px 20px; } .text > p { font-size: 16px; } }
.saves svg { margin-right: 6px; }
@media (max-width: 480px) { .unit { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); } }
</style>
