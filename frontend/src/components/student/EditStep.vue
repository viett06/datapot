<script setup>
import { computed, inject, nextTick, onBeforeUnmount, ref, watch } from 'vue'
import { Keyboard, LoaderCircle, ShieldCheck, Trash2, TriangleAlert, Undo2, WandSparkles } from '@lucide/vue'
import { vAutosize } from '../../lib/autosize.js'
import { CHANNELS, PARAGRAPH_REWRITES, REWRITES } from '../../lib/labels.js'
import { markTerms, splitParagraphs } from '../../lib/text.js'

const props = defineProps({ project: { type: Object, required: true }, writtenIn: { type: Number, default: 0 } })
defineEmits(['again'])
const { send, timer } = inject('student')

const post = computed(() => props.project.post)
const channel = ref(post.value.versions[0].channel)
const version = computed(() => post.value.versions.find((item) => item.channel === channel.value))
const primary = computed(() => post.value.versions[0])
const title = ref(version.value.title)
const body = ref(version.value.body)
const consent = ref(false)
const busy = ref('')
const error = ref('')
const bodyBox = ref(null)
// Mặc định chạm vào đoạn để AI chỉnh; gõ tay chỉ là lựa chọn thêm.
const typing = ref(false)
const selected = ref(-1)
const history = ref([])
let saveTimer
let saving = Promise.resolve()

const dirty = () => title.value !== version.value.title || body.value !== version.value.body
const parts = computed(() => splitParagraphs(body.value))
const flagged = computed(() => version.value.findings.map((finding) => finding.text))
const undoable = computed(() => history.value.findLast((item) => item.channel === channel.value))
const buttonLabel = computed(() => ({
  published: 'Duyệt và đăng lên trang nội bộ', company_review: 'Duyệt và gửi công ty', marketing_review: 'Duyệt và gửi Marketing',
}[props.project.policy.next_status]))

function show() {
  title.value = version.value.title
  body.value = version.value.body
}

async function guard(name, action) {
  busy.value = name
  error.value = ''
  try {
    await action()
  } catch (problem) {
    error.value = problem.message
  } finally {
    busy.value = ''
  }
}

// Gọi lần lượt để lần lưu cũ không ghi đè lần lưu mới.
function save(confirmed = post.value.confirmed_terms) {
  clearTimeout(saveTimer)
  const target = channel.value
  const command = { title: title.value.replace(/\s+/g, ' ').trim(), body: body.value.trim(), confirmed_terms: confirmed }
  if (!command.title || !command.body) return Promise.reject(new Error('Tiêu đề và nội dung không được để trống.'))
  saving = saving.catch(() => {}).then(() => send('PUT', `/posts/${post.value.id}/versions/${target}`, command))
  return saving
}
const flush = () => (dirty() ? save() : saving.catch(() => {}))

watch([title, body], () => {
  clearTimeout(saveTimer)
  if (!dirty()) return
  error.value = '' // đang sửa thì lời báo cũ không còn đúng
  saveTimer = setTimeout(() => save().catch((problem) => { error.value = problem.message }), 900)
})
onBeforeUnmount(() => { if (dirty()) save().catch(() => {}) })

const pick = (next) => guard('pick', async () => {
  await flush()
  channel.value = next
  selected.value = -1
  show()
})
const remember = () => history.value.push({ channel: channel.value, title: title.value, body: body.value })
// Không có paragraph thì chỉnh cả bài.
const rewrite = (action, paragraph) => guard(`${action}-${paragraph ?? 'all'}`, async () => {
  await flush()
  const before = { channel: channel.value, title: title.value, body: body.value }
  await send('POST', `/posts/${post.value.id}/versions/${channel.value}/rewrite`, { action, paragraph })
  history.value.push(before)
  show()
})
const removePart = (index) => guard('remove', async () => {
  remember()
  body.value = parts.value.filter((_, at) => at !== index).join('\n\n')
  selected.value = -1
  await save()
})
const undo = () => guard('undo', async () => {
  const last = undoable.value
  history.value = history.value.filter((item) => item !== last)
  title.value = last.title
  body.value = last.body
  selected.value = -1
  await save()
})
function toggleTyping() {
  typing.value = !typing.value
  selected.value = -1
}
const confirm = (finding) => guard('confirm', () => save([...new Set([...post.value.confirmed_terms, finding.text])]))

async function locate(finding) {
  const at = parts.value.findIndex((part) => part.includes(finding.text))
  if (!typing.value && at >= 0) {
    selected.value = at
    await nextTick()
    document.getElementById(`part-${at}`)?.scrollIntoView({ block: 'center' })
    return
  }
  const start = body.value.indexOf(finding.text)
  const box = bodyBox.value
  if (start < 0 || !box) return
  box.focus()
  box.setSelectionRange(start, start + finding.text.length)
}

const submit = () => guard('submit', async () => {
  await flush()
  if (primary.value.findings.length) {
    channel.value = primary.value.channel
    show()
    throw new Error(`Bản ${CHANNELS[primary.value.channel]} còn chỗ cần xem lại.`)
  }
  await send('POST', `/posts/${post.value.id}/submit`, {
    consent: consent.value, confirmed_terms: post.value.confirmed_terms, active_seconds: timer.seconds(),
  })
  scrollTo({ top: 0 })
})
</script>

<template>
  <div class="stack-lg">
    <header class="stack">
      <h1>Duyệt bài AI viết</h1>
      <p><template v-if="writtenIn">AI viết xong {{ post.versions.length }} bản trong {{ writtenIn }} giây. </template>Chạm vào một đoạn để AI chỉnh đúng đoạn đó, hoặc tự gõ.</p>
      <p v-if="post.review_note" class="notice notice-gold"><TriangleAlert :size="18" /><span><strong>Người duyệt nhắn:</strong> {{ post.review_note }}</span></p>
    </header>

    <div>
      <div class="tabs" role="tablist" aria-label="Bản theo nơi đăng">
        <button v-for="item in post.versions" :key="item.channel" type="button" role="tab" :aria-selected="item.channel === channel"
          :disabled="Boolean(busy)" @click="pick(item.channel)">
          {{ CHANNELS[item.channel] }}<TriangleAlert v-if="item.findings.length" :size="15" aria-label="còn chỗ cần xem lại" />
        </button>
      </div>
      <section class="editor" role="tabpanel">
        <textarea v-model="title" v-autosize="title" class="title" rows="1" maxlength="200" aria-label="Tiêu đề" @keydown.enter.prevent />
        <textarea v-if="typing" ref="bodyBox" v-model="body" v-autosize="body" class="body" maxlength="6000" aria-label="Nội dung" />
        <div v-else class="parts">
          <div v-for="(part, index) in parts" :id="`part-${index}`" :key="index" class="part" :class="{ open: selected === index }">
            <button type="button" class="text" :aria-expanded="selected === index" @click="selected = selected === index ? -1 : index">
              <template v-for="(piece, at) in markTerms(part, flagged)" :key="at"><mark v-if="piece.flagged">{{ piece.text }}</mark><template v-else>{{ piece.text }}</template></template>
            </button>
            <div v-if="selected === index" class="tools" role="group" aria-label="Chỉnh đoạn này">
              <button v-for="(label, action) in PARAGRAPH_REWRITES" :key="action" type="button" class="btn btn-line btn-sm" :disabled="Boolean(busy)" @click="rewrite(action, index)">
                <LoaderCircle v-if="busy === `${action}-${index}`" class="spin" :size="15" />{{ label }}
              </button>
              <button v-if="parts.length > 1" type="button" class="btn btn-danger btn-sm" :disabled="Boolean(busy)" @click="removePart(index)"><Trash2 :size="15" /> Bỏ đoạn</button>
            </div>
          </div>
        </div>
        <div class="chips">
          <span class="row small"><WandSparkles :size="17" /> Cả bài</span>
          <button v-for="(label, action) in REWRITES" :key="action" type="button" class="btn btn-line btn-sm" :disabled="Boolean(busy)" @click="rewrite(action)">
            <LoaderCircle v-if="busy === `${action}-all`" class="spin" :size="15" />{{ label }}
          </button>
        </div>
        <div class="foot">
          <button type="button" class="btn btn-text btn-sm" :disabled="!undoable || Boolean(busy)" @click="undo"><Undo2 :size="16" /> Hoàn tác</button>
          <button type="button" class="btn btn-text btn-sm" @click="toggleTyping"><Keyboard :size="16" /> {{ typing ? 'Quay lại chạm để chỉnh' : 'Tự gõ' }}</button>
        </div>
      </section>
    </div>

    <section v-if="version.findings.length" class="findings stack" aria-live="polite">
      <h2>{{ version.findings.length }} chỗ cần bạn xem lại</h2>
      <div v-for="finding in version.findings" :key="finding.text" class="finding">
        <p><mark>{{ finding.text }}</mark> {{ finding.message }}</p>
        <div class="row">
          <button type="button" class="btn btn-line btn-sm" @click="locate(finding)">Tìm trong bài</button>
          <button v-if="finding.can_confirm" type="button" class="btn btn-text btn-sm" :disabled="Boolean(busy)" @click="confirm(finding)">Đúng, giữ lại</button>
        </div>
      </div>
    </section>
    <p v-else class="notice ok"><ShieldCheck :size="18" /> Đã đối chiếu: không lộ dữ liệu, mọi con số đều có trong bài của bạn hoặc do bạn xác nhận.</p>

    <details v-if="project.masked.length" class="small">
      <summary>AI không được thấy {{ project.masked.length }} thông tin trong bài gốc</summary>
      <ul class="masked"><li v-for="item in project.masked" :key="item.original" class="tag tag-plain">{{ item.original }}</li></ul>
    </details>

    <section class="card stack">
      <label class="consent"><input v-model="consent" type="checkbox">
        <span>Mình đồng ý đăng bài này kèm tên mình và lời nhận xét của giảng viên{{ project.praise ? '' : ' (nếu có)' }}. Mình rút bài được bất cứ lúc nào.</span></label>
      <p v-if="error" class="notice notice-red" role="alert">{{ error }}</p>
      <button type="button" class="btn btn-gold btn-block" :disabled="!consent || Boolean(busy)" @click="submit">
        <LoaderCircle v-if="busy === 'submit'" class="spin" :size="18" /> {{ buttonLabel }}
      </button>
      <p class="small muted">{{ project.policy.message }} Các bản {{ post.versions.slice(1).map((item) => CHANNELS[item.channel]).join(', ') }} để bạn tự sao chép sau khi gửi.</p>
    </section>
    <button type="button" class="btn btn-text" :disabled="Boolean(busy)" @click="$emit('again')">Đổi mục đích hoặc giọng văn, viết lại từ đầu</button>
  </div>
</template>

<style scoped>
.tabs { display: flex; gap: 4px; }
.tabs button { display: inline-flex; align-items: center; gap: 6px; padding: 10px 16px; border: 1px solid transparent; border-bottom: 0; border-radius: var(--radius) var(--radius) 0 0; background: none; color: var(--muted); font-weight: 600; font-size: 15px; }
.tabs button:disabled { opacity: 1; }
.tabs [aria-selected='true'] { background: #fff; border-color: var(--line); color: var(--ink); box-shadow: 0 1px 0 #fff; position: relative; }
.tabs svg { color: var(--red); }
.editor { background: #fff; border: 1px solid var(--line); border-radius: 0 var(--radius-lg) var(--radius-lg); box-shadow: var(--shadow); }
.title, .body { display: block; width: 100%; border: 0; background: none; padding-inline: 20px; color: var(--ink); resize: none; overflow: hidden; }
.title { padding-top: 20px; font-size: 20px; font-weight: 700; line-height: 1.35; }
.body { padding-block: 12px 20px; line-height: 1.65; min-height: 240px; }
.title:focus-visible, .body:focus-visible { outline: none; }
.editor:focus-within { border-color: var(--blue); }
.parts { padding: 8px 8px 12px; }
.part { border-radius: var(--radius); border: 1px solid transparent; }
.part .text { display: block; width: 100%; padding: 9px 12px; border: 0; background: none; text-align: left; line-height: 1.65; color: var(--ink); white-space: pre-line; border-radius: inherit; }
.part:not(.open) .text:hover { background: var(--blue-soft); }
.part.open { border-color: var(--blue); background: var(--blue-soft); }
.tools { display: flex; flex-wrap: wrap; gap: 8px; padding: 2px 12px 12px; }
.foot { display: flex; justify-content: space-between; padding: 4px 14px 8px; }
.chips .row { gap: 6px; color: var(--muted); }
.chips { display: flex; align-items: center; flex-wrap: wrap; gap: 8px; padding: 12px 20px; border-top: 1px solid var(--line); color: var(--blue); }
.findings { padding: 18px 20px; border-radius: var(--radius-lg); background: var(--red-soft); }
.finding { padding: 12px 14px; background: #fff; border-radius: var(--radius); }
mark { background: #ffd9d4; color: #7d241b; font-weight: 600; padding: 1px 2px; border-radius: 4px; }
.finding .row { margin-top: 8px; gap: 6px; }
.ok { background: var(--green-soft); color: #14553a; }
summary { cursor: pointer; color: var(--blue); }
.masked { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }
.masked .tag { white-space: normal; font-weight: 500; }
.consent { display: flex; gap: 12px; align-items: flex-start; color: var(--ink); cursor: pointer; }
.consent input { width: 20px; height: 20px; margin: 2px 0 0; accent-color: var(--blue); flex: none; }
@media (max-width: 480px) { .tabs button { padding: 10px 11px; font-size: 14px; } .title, .body, .chips { padding-inline: 15px; } .parts { padding-inline: 4px; } .part .text { padding-inline: 11px; } .tools { padding-inline: 11px; } }
</style>
