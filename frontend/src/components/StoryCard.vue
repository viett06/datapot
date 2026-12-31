<script setup>
import { Bookmark } from '@lucide/vue'
import Avatar from './Avatar.vue'

defineProps({ story: { type: Object, required: true }, to: { type: [String, Object], required: true } })
</script>

<template>
  <RouterLink :to="to" class="story card">
    <h2>{{ story.title }}</h2>
    <p class="excerpt">{{ story.excerpt }}</p>
    <p v-if="story.impact" class="impact">{{ story.impact }}</p>
    <footer>
      <Avatar :name="story.student_name" :size="38" />
      <span class="who"><strong>{{ story.student_name }}</strong><small>{{ story.course_name }}</small></span>
      <span v-if="story.saves" class="saves"><Bookmark :size="15" aria-hidden="true" /> {{ story.saves }}<span class="sr"> người lưu</span></span>
    </footer>
  </RouterLink>
</template>

<style scoped>
.story { display: flex; flex-direction: column; gap: 14px; height: 100%; padding: 24px; color: inherit; text-decoration: none; transition: border-color .15s, box-shadow .15s; }
.story:hover { border-color: var(--blue); box-shadow: 0 2px 4px rgba(16, 27, 51, .06), 0 12px 30px rgba(16, 27, 51, .1); }
h2 { font-size: 19px; line-height: 1.35; }
.excerpt { font-size: 15.5px; display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }
.impact { margin-top: auto; padding-left: 13px; border-left: 3px solid var(--gold); color: var(--ink); font-size: 15px; font-weight: 600; line-height: 1.45; }
footer { display: flex; align-items: center; gap: 11px; padding-top: 16px; border-top: 1px solid var(--line); }
.excerpt + footer { margin-top: auto; }
.who { min-width: 0; line-height: 1.35; }
.who strong { display: block; color: var(--ink); font-size: 15px; }
.who small { font-size: 13.5px; color: var(--muted); }
.saves { display: inline-flex; align-items: center; gap: 4px; margin-left: auto; font-size: 14px; color: var(--muted); font-variant-numeric: tabular-nums; }
</style>
