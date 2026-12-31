<script setup>
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '../api.js'
import Avatar from '../components/Avatar.vue'
import PageState from '../components/PageState.vue'
import PraiseQuote from '../components/PraiseQuote.vue'
import StoryCard from '../components/StoryCard.vue'

const route = useRoute()
const profile = ref(null)
const error = ref('')

async function load() {
  error.value = ''
  try {
    profile.value = await api('GET', `/profiles/${encodeURIComponent(route.params.slug)}`)
    document.title = `${profile.value.name} | Datapot`
  } catch (problem) {
    error.value = problem.message
  }
}
onMounted(load)
</script>

<template>
  <main class="wrap page">
    <PageState v-if="!profile" :error="error" :retry="load" />
    <div v-else class="stack-lg">
      <header class="top">
        <Avatar :name="profile.name" :size="72" />
        <div><h1>{{ profile.name }}</h1><p class="muted">{{ profile.stories.length }} sản phẩm đã công bố cùng Datapot</p></div>
      </header>
      <div v-if="profile.praises.length" class="praises"><PraiseQuote v-for="praise in profile.praises" :key="praise.text" :praise="praise" /></div>
      <ul class="grid"><li v-for="story in profile.stories" :key="story.slug"><StoryCard :story="story" :to="`/cau-chuyen/${story.slug}`" /></li></ul>
    </div>
  </main>
</template>

<style scoped>
.top { display: flex; align-items: center; gap: 20px; }
.top p { margin-top: 4px; font-size: 17px; }
/* auto-fit: ít bài thì thẻ tự rộng ra, không để lại cột trống. */
.grid, .praises { display: grid; gap: 24px; grid-template-columns: repeat(auto-fit, minmax(min(100%, 330px), 1fr)); }
</style>
