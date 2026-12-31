<script setup>
import { computed, inject, onMounted, ref } from 'vue'
import { Bookmark, Copy, HeartHandshake } from '@lucide/vue'
import { api } from '../../api.js'
import { CHANNELS } from '../../lib/labels.js'
import CopyButton from '../CopyButton.vue'

const props = defineProps({ project: { type: Object, required: true }, page: { type: Object, required: true } })
const { send } = inject('student')

const NEXT = {
  company_review: ['Bài đã gửi, đang chờ công ty duyệt', 'Sau khi công ty đồng ý, Marketing Datapot sẽ duyệt để đăng lên web.'],
  marketing_review: ['Bài đã gửi, đang chờ Marketing duyệt', 'Trong lúc chờ, bạn đăng lên trang cá nhân được ngay bằng các bản bên dưới.'],
}
const OPEN = { linkedin: 'https://www.linkedin.com/feed/', facebook: 'https://www.facebook.com/' }

const post = computed(() => props.project.post)
const published = computed(() => post.value.status === 'published')
const storyUrl = computed(() => `${location.origin}/cau-chuyen/${post.value.slug}`)
const profileUrl = `${location.origin}/ho-so/${props.page.student_slug}`
const copies = computed(() => post.value.can_copy ? post.value.versions.slice(1) : [])
const asking = ref(false)
const error = ref('')
// Giữ dấu "mới" trong lần xem này dù đã báo là đã đọc.
const thanks = props.project.thanks

const textOf = (version) => {
  const link = published.value && post.value.audience === 'public' ? `\n\n${storyUrl.value}` : ''
  return `${version.channel === 'email' ? `${version.title}\n\n` : ''}${version.body}${link}`
}

async function withdraw() {
  error.value = ''
  try {
    await send('POST', `/posts/${post.value.id}/withdraw`)
  } catch (problem) {
    error.value = problem.message
  }
}
onMounted(() => {
  if (props.project.new_reactions) api('POST', '/share/seen', { as: 'student' }).catch(() => {})
})
</script>

<template>
  <div class="stack-lg">
    <header class="stack">
      <template v-if="published">
        <h1>{{ post.saves ? `${post.saves} người đã lưu bài của bạn` : 'Bài của bạn đã được đăng' }}</h1>
        <p v-if="post.audience === 'public'"><RouterLink :to="`/cau-chuyen/${post.slug}`">{{ post.versions[0].title }}</RouterLink></p>
        <p v-else>“{{ post.versions[0].title }}” đang hiện ở trang nội bộ của công ty.</p>
      </template>
      <template v-else>
        <h1>{{ NEXT[post.status][0] }}</h1>
        <p>{{ NEXT[post.status][1] }}</p>
      </template>
    </header>

    <section v-if="published" class="stack">
      <h2>Lời cảm ơn gửi tới bạn</h2>
      <p v-if="!thanks.length" class="muted"><Bookmark :size="16" /> Chưa có lời nhắn nào. Khi có người lưu hoặc cảm ơn, bạn sẽ thấy ở đây.</p>
      <blockquote v-for="(item, index) in thanks" :key="index" class="thanks" :class="{ fresh: item.is_new }">
        <HeartHandshake :size="20" /><div><p>{{ item.message }}</p><footer class="small">{{ item.sender_name || 'Một người đọc' }}<span v-if="item.is_new" class="tag tag-gold">Mới</span></footer></div>
      </blockquote>
    </section>

    <section v-if="copies.length" class="stack">
      <h2>Đăng thêm ở nơi khác</h2>
      <div v-for="version in copies" :key="version.channel" class="card copy">
        <h3>{{ CHANNELS[version.channel] }}</h3>
        <p class="preview">{{ version.body.replace(/\n+/g, ' ') }}</p>
        <p v-if="version.findings.length" class="small muted">Bản này còn chỗ chưa được xác nhận nên chưa sao chép được.</p>
        <div v-else class="row">
          <CopyButton :text="textOf(version)" :open="OPEN[version.channel]" class="btn-primary"><Copy :size="16" />
            {{ OPEN[version.channel] ? `Sao chép và mở ${CHANNELS[version.channel]}` : 'Sao chép bài' }}</CopyButton>
          <span v-if="OPEN[version.channel]" class="small muted">Dán vào ô viết bài là xong.
            <a :href="OPEN[version.channel]" target="_blank" rel="noopener noreferrer">Tự mở {{ CHANNELS[version.channel] }}</a></span>
        </div>
      </div>
    </section>

    <section v-if="published && post.audience === 'public'" class="card stack">
      <h2>Hồ sơ năng lực của bạn</h2>
      <p>Mọi bài đã đăng và lời nhận xét của giảng viên nằm ở một trang, tiện gắn vào CV.</p>
      <div class="row">
        <CopyButton :text="profileUrl" class="btn-line"><Copy :size="16" /> Sao chép link hồ sơ</CopyButton>
        <RouterLink :to="`/ho-so/${page.student_slug}`" class="btn btn-text btn-sm">Xem hồ sơ</RouterLink>
      </div>
    </section>

    <div class="small">
      <button v-if="!asking" type="button" class="btn btn-text btn-sm" @click="asking = true">Rút bài này</button>
      <div v-else class="notice notice-red between row">
        <span>Bài sẽ biến mất khỏi {{ post.audience === 'public' ? 'web' : 'trang nội bộ' }} ngay. Bạn có thể gửi lại sau.</span>
        <span class="row"><button type="button" class="btn btn-danger btn-sm" @click="withdraw">Rút bài</button><button type="button" class="btn btn-text btn-sm" @click="asking = false">Giữ bài</button></span>
      </div>
      <p v-if="error" class="notice notice-red" role="alert">{{ error }}</p>
    </div>
  </div>
</template>

<style scoped>
.thanks { display: flex; gap: 12px; padding: 14px 16px; border: 1px solid var(--line); border-radius: var(--radius); background: #fff; }
.thanks.fresh { background: var(--gold-soft); border-color: var(--gold-line); }
.thanks svg { color: var(--gold-dark); margin-top: 2px; }
.thanks p { color: var(--ink); }
.thanks footer { display: flex; align-items: center; gap: 8px; color: var(--muted); margin-top: 2px; }
.copy { display: grid; gap: 10px; }
.preview { display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }
.muted svg { vertical-align: -3px; }
</style>
