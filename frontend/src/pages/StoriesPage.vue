<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '../api.js'
import FeaturedStory from '../components/FeaturedStory.vue'
import PageState from '../components/PageState.vue'
import StoryCard from '../components/StoryCard.vue'
import { spanOf, splitFeatured } from '../lib/grid.js'

const route = useRoute()
const internal = Boolean(route.meta.reader)
const list = ref(null)
const error = ref('')
const shown = computed(() => splitFeatured(list.value.stories))

async function load() {
  error.value = ''
  try {
    list.value = await api('GET', '/stories', { as: internal ? 'reader' : '' })
  } catch (problem) {
    error.value = problem.message
  }
}
const target = (story) => internal ? { path: `/noi-bo/${story.slug}`, hash: route.hash } : `/cau-chuyen/${story.slug}`
onMounted(load)
</script>

<template>
  <main>
    <section class="hero" :class="{ tall: list && shown.featured }">
      <div class="wrap">
        <template v-if="internal">
          <h1>{{ list ? `Đồng nghiệp tại ${list.company_name} đã làm được gì` : 'Trang nội bộ' }}</h1>
          <p>Bài của các lớp Datapot tại công ty. Trang này chỉ mở được bằng link nội bộ.</p>
        </template>
        <template v-else>
          <h1>Câu chuyện học viên</h1>
          <p>Bài cuối khóa giải quyết một việc thật: làm bằng cách nào, thay đổi được gì.</p>
        </template>
      </div>
    </section>
    <div class="wrap page">
      <PageState v-if="!list" :error="error" :retry="load" />
      <p v-else-if="!list.stories.length" class="empty muted">Chưa có bài nào được đăng ở đây.</p>
      <template v-else>
        <FeaturedStory v-if="shown.featured" :story="shown.featured" :to="target(shown.featured)" class="lift" />
        <ul v-if="shown.rest.length" class="grid">
          <li v-for="(story, index) in shown.rest" :key="story.slug" :style="{ '--span': spanOf(index, shown.rest.length) }"><StoryCard :story="story" :to="target(story)" /></li>
        </ul>
      </template>
    </div>
  </main>
</template>

<style scoped>
.hero { background: var(--ink); color: #cdd7e8; text-align: center; padding-block: 56px 60px; }
.hero.tall { padding-bottom: 148px; }
.hero h1 { color: #fff; font-size: clamp(30px, 4.4vw, 46px); }
.hero p { margin: 14px auto 0; max-width: 34em; font-size: 18px; text-wrap: balance; }
.page { padding-top: 40px; }
.lift { margin-top: -132px; margin-bottom: 24px; }
.grid { display: grid; gap: 24px; grid-template-columns: repeat(6, 1fr); }
.grid li { grid-column: span var(--span); }
.empty { padding: 60px 0; text-align: center; }
@media (max-width: 960px) {
  .grid { grid-template-columns: 1fr 1fr; }
  .grid li { grid-column: auto; }
  .grid li:last-child:nth-child(odd) { grid-column: 1 / -1; }
}
@media (max-width: 640px) {
  .hero { padding-block: 34px 40px; }
  .hero.tall { padding-bottom: 104px; }
  .hero p { font-size: 16.5px; }
  .page { padding-top: 24px; }
  .lift { margin-top: -88px; margin-bottom: 16px; }
  .grid { grid-template-columns: 1fr; gap: 16px; }
}
</style>
