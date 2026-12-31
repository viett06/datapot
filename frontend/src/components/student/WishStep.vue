<script setup>
import { onBeforeUnmount, ref } from 'vue'
import { Mic, ShieldCheck, Square } from '@lucide/vue'
import { PURPOSES, TONES } from '../../lib/labels.js'
import { canDictate, dictate } from '../../lib/speech.js'

// draft: ý muốn vừa nhập, để quay lại từ bước AI soạn không bị mất.
const props = defineProps({ project: { type: Object, required: true }, draft: { type: Object, default: null } })
const emit = defineEmits(['write'])

const rewriting = Boolean(props.project.post)
const previous = props.draft ?? props.project.post
const purpose = ref(previous?.purpose ?? 'tips')
const tone = ref(previous?.tone ?? 'friendly')
const wish = ref(previous?.wish ?? '')
const error = ref('')
const listening = ref(false)
let stop = null

function toggleMic() {
  if (listening.value) return stop()
  const typed = wish.value.trim()
  error.value = ''
  listening.value = true
  stop = dictate({
    onText: (spoken) => { wish.value = [typed, spoken].filter(Boolean).join(' ').slice(0, 600) },
    onEnd: (problem) => { listening.value = false; error.value = problem },
  })
}
onBeforeUnmount(() => stop?.())

function write() {
  stop?.()
  emit('write', { purpose: purpose.value, tone: tone.value, wish: wish.value.trim() })
}
</script>

<template>
  <form class="stack-lg" @submit.prevent="write">
    <header class="stack"><h1>Bạn muốn bài này nói điều gì?</h1><p>AI viết theo ý bạn, từ những gì có trong bài đã nộp.</p></header>
    <fieldset>
      <legend>Mục đích</legend>
      <div class="choices">
        <label v-for="(item, key) in PURPOSES" :key="key" class="choice">
          <input v-model="purpose" type="radio" name="purpose" :value="key"><strong>{{ item.name }}</strong><small>{{ item.note }}</small>
        </label>
      </div>
    </fieldset>
    <fieldset>
      <legend>Giọng văn</legend>
      <div class="choices">
        <label v-for="(name, key) in TONES" :key="key" class="choice"><input v-model="tone" type="radio" name="tone" :value="key"><strong>{{ name }}</strong></label>
      </div>
    </fieldset>
    <div class="field">
      <label for="wish">Điều bạn muốn nhấn mạnh <span class="muted">(không bắt buộc)</span></label>
      <textarea id="wish" v-model="wish" class="input" rows="3" maxlength="600" placeholder="Ví dụ: Kể kỹ phần tách giá vốn, vì mình làm lại phần đó ba lần." />
      <div v-if="canDictate()" class="row">
        <button type="button" class="btn btn-sm" :class="listening ? 'btn-danger' : 'btn-line'" @click="toggleMic">
          <component :is="listening ? Square : Mic" :size="16" /> {{ listening ? 'Dừng' : 'Nói thay vì gõ' }}
        </button>
        <span class="small muted" role="status">{{ listening ? 'Đang nghe. Đừng đọc tên khách hàng hay số liệu mật.' : 'Giọng nói do trình duyệt chuyển thành chữ.' }}</span>
      </div>
    </div>
    <p class="notice"><ShieldCheck :size="18" /> Tên, số tiền và liên hệ trong bài được che trước khi gửi cho AI. Chưa có gì được đăng ở bước này.</p>
    <p v-if="error" class="notice notice-red" role="alert">{{ error }}</p>
    <button class="btn btn-gold btn-block">{{ rewriting ? 'Để AI viết lại' : 'Để AI viết bài' }}</button>
    <p v-if="rewriting" class="small muted center">Các chỗ bạn đã sửa ở bản cũ sẽ được thay bằng bản mới.</p>
  </form>
</template>

<style scoped>
fieldset { border: 0; padding: 0; margin: 0; }
legend { font-weight: 600; color: var(--ink); font-size: 15px; margin-bottom: 8px; padding: 0; }
.choices { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }
.choice { position: relative; padding: 12px 14px; border: 1px solid #c4d0e0; border-radius: var(--radius); background: #fff; cursor: pointer; }
.choice:hover { border-color: var(--blue); }
.choice:has(:checked) { border-color: var(--blue); background: var(--blue-soft); box-shadow: inset 0 0 0 1px var(--blue); }
.choice:has(:focus-visible) { outline: 3px solid var(--gold); outline-offset: 2px; }
.choice input { position: absolute; opacity: 0; }
.choice strong { display: block; color: var(--ink); font-weight: 600; }
.choice small { color: var(--muted); font-size: 13.5px; }
.center { text-align: center; margin-top: -16px; }
@media (max-width: 480px) { .choices { gap: 8px; } .choice { padding: 10px; } .choice strong { font-size: 14.5px; } .choice small { font-size: 12.5px; line-height: 1.35; display: block; } }
</style>
