<script setup>
import { computed } from 'vue'
import { Check, Copy, HeartHandshake, LoaderCircle, TriangleAlert } from '@lucide/vue'
import { api } from '../../api.js'
import { formatDate, POST_STATUS } from '../../lib/labels.js'
import { feedbackMessage, inviteMessage, studentLink } from '../../lib/messages.js'
import CopyButton from '../CopyButton.vue'

const props = defineProps({ project: { type: Object, required: true } })
const emit = defineEmits(['changed'])

const posted = computed(() => props.project.post_status === 'published')
const stages = computed(() => {
  const { link, status, praise } = props.project
  return [status !== 'empty', Boolean(link?.opened_at), status === 'ready', Boolean(praise), posted.value]
})
const progress = computed(() => {
  const { post_status: post, link, status, praise } = props.project
  if (post) return POST_STATUS[post]
  if (status === 'analyzing') return 'AI đang phân tích'
  if (status === 'failed') return 'AI chưa phân tích được'
  if (status === 'ready') return praise ? 'Chờ học viên viết bài' : 'Chờ giảng viên nhận xét'
  if (link?.opened_at) return status === 'empty' ? 'Đã mở link, chưa nộp bài' : 'Đã mở link'
  return link?.sent_at ? `Đã gửi link ${formatDate(link.sent_at)}` : 'Chưa gửi link'
})

async function invite() {
  const sent = await api('POST', `/projects/${props.project.id}/link`, { as: 'staff' })
  return inviteMessage({ project: props.project, invite: sent, origin: location.origin })
}
const feedback = () => feedbackMessage({
  studentName: props.project.student_name, count: props.project.new_reactions, link: studentLink(location.origin, props.project.link.token),
})
</script>

<template>
  <tr>
    <th scope="row"><strong>{{ project.student_name }}</strong><small v-if="project.title">{{ project.title }}</small><small class="now" :class="{ good: posted }">{{ progress }}</small></th>
    <td v-for="(done, index) in stages" :key="index" class="stage">
      <LoaderCircle v-if="index === 2 && project.status === 'analyzing'" class="spin" :size="18" aria-label="đang chạy" />
      <TriangleAlert v-else-if="index === 2 && project.status === 'failed'" class="bad" :size="18" aria-label="cần chạy lại" />
      <span v-else-if="done" class="dot"><Check :size="14" :stroke-width="3" aria-label="xong" /></span>
      <span v-else class="dot wait"><span class="sr">chưa</span></span>
    </td>
    <td class="act">
      <CopyButton v-if="project.new_reactions && project.link" :text="feedback" class="btn-gold btn-sm"><HeartHandshake :size="16" /> Báo {{ project.new_reactions }} phản hồi mới</CopyButton>
      <CopyButton v-else-if="!posted" :text="invite" class="btn-sm" :class="project.link?.sent_at ? 'btn-line' : 'btn-primary'" @copied="emit('changed')">
        <Copy :size="16" /> {{ project.link?.sent_at ? 'Sao chép lại lời mời' : 'Sao chép lời mời' }}
      </CopyButton>
    </td>
  </tr>
</template>

<style scoped>
tr { border-top: 1px solid var(--line); }
th, td { padding: 15px 12px; }
th { padding-left: 22px; text-align: left; font-weight: 400; }
strong { display: block; color: var(--ink); font-weight: 600; }
small { display: block; font-size: 14px; color: var(--muted); line-height: 1.45; }
.now { color: var(--blue-dark); }
.good { color: var(--green); font-weight: 600; }
.stage { width: 88px; text-align: center; }
.stage svg { vertical-align: middle; color: var(--blue); }
.stage .bad { color: var(--red); }
.dot { display: inline-grid; place-items: center; width: 24px; height: 24px; border-radius: 50%; background: var(--green); vertical-align: middle; }
.stage .dot svg { color: #fff; }
.dot.wait { background: none; border: 2px solid var(--line); }
.act { padding-right: 22px; text-align: right; white-space: nowrap; }
@media (max-width: 860px) {
  tr { display: grid; gap: 10px; padding: 16px; }
  th, td { padding: 0; }
  .stage { display: none; }
  .act { text-align: left; }
}
</style>
