<script setup>
import { ref, useId } from 'vue'
import { FileText, Link2, Upload, X } from '@lucide/vue'

// Một bài nộp vào được bằng ba cách; chỉ cách đang chọn được gửi đi.
defineProps({ label: { type: String, required: true }, note: { type: String, default: '' }, required: Boolean })
const model = defineModel({ type: Object, required: true }) // { kind: 'url' | 'file' | 'text', value }
const KINDS = { url: ['Dán link', Link2], file: ['Tải file', Upload], text: ['Dán nội dung', FileText] }
const id = useId()
const dragging = ref(false)

const pick = (kind) => { if (kind !== model.value.kind) model.value = { kind, value: kind === 'file' ? null : '' } }
const take = (file) => { if (file) model.value = { kind: 'file', value: file } }
function drop(event) {
  dragging.value = false
  take(event.dataTransfer.files[0])
}
</script>

<template>
  <fieldset class="work">
    <legend>{{ label }}</legend>
    <p v-if="note" class="small muted">{{ note }}</p>
    <div class="kinds" role="group" :aria-label="`Cách đưa ${label}`">
      <button v-for="([name, icon], kind) in KINDS" :key="kind" type="button" :aria-pressed="model.kind === kind" @click="pick(kind)"><component :is="icon" :size="16" /> {{ name }}</button>
    </div>
    <template v-if="model.kind === 'url'">
      <input :id="id" class="input" type="url" :value="model.value" :required="required" maxlength="2000" :aria-label="`Link ${label}`" placeholder="https://docs.google.com/…" @input="model = { kind: 'url', value: $event.target.value }">
      <p class="small muted">Google Docs, Slides, Sheets hoặc Drive, để ở chế độ “Bất kỳ ai có đường liên kết”.</p>
    </template>
    <template v-else-if="model.kind === 'file'">
      <p v-if="model.value" class="chosen"><FileText :size="18" /> <span>{{ model.value.name }}</span>
        <button type="button" aria-label="Bỏ file này" @click="model = { kind: 'file', value: null }"><X :size="17" /></button></p>
      <label v-else class="drop" :class="{ over: dragging }" @dragover.prevent="dragging = true" @dragleave="dragging = false" @drop.prevent="drop">
        <Upload :size="22" /><span><b>Chọn file</b> hoặc kéo thả vào đây</span>
        <input type="file" accept=".pdf,.docx,.pptx,.xlsx,.txt,.md" :required="required" :aria-label="`File ${label}`" @change="take($event.target.files[0])">
      </label>
      <p class="small muted">PDF, Word, PowerPoint, Excel, TXT, tối đa 10 MB. Chỉ giữ phần chữ, không lưu file.</p>
    </template>
    <textarea v-else class="input" rows="7" :value="model.value" :required="required" minlength="40" :aria-label="`Nội dung ${label}`" placeholder="Bài làm gì, làm bằng cách nào, kết quả ra sao" @input="model = { kind: 'text', value: $event.target.value }" />
  </fieldset>
</template>

<style scoped>
.work { display: grid; gap: 10px; align-content: start; border: 0; margin: 0; padding: 0; min-width: 0; }
legend { padding: 0; margin-bottom: 6px; font-weight: 700; color: var(--ink); }
legend + .muted { margin-top: -6px; }
.kinds { display: flex; flex-wrap: wrap; gap: 6px; }
.kinds button { display: inline-flex; align-items: center; gap: 6px; padding: 7px 12px; border: 1px solid transparent; border-radius: 8px; background: #edf1f7; color: var(--text); font-size: 14.5px; font-weight: 600; }
.kinds button:hover { color: var(--blue); }
.kinds [aria-pressed='true'] { background: var(--blue-soft); border-color: var(--blue); color: var(--blue-dark); }
.drop { position: relative; display: flex; align-items: center; justify-content: center; gap: 12px; padding: 24px 16px; border: 1.5px dashed #b4c4d9; border-radius: var(--radius); background: #fafcff; cursor: pointer; }
.drop:hover, .drop.over { border-color: var(--blue); background: var(--blue-soft); }
.drop:focus-within { outline: 3px solid var(--gold); outline-offset: 2px; }
.drop svg, .drop b { color: var(--blue); }
.drop input { position: absolute; inset: 0; opacity: 0; cursor: pointer; }
.chosen { display: flex; align-items: center; gap: 10px; padding: 12px 14px; border: 1px solid var(--line); border-radius: var(--radius); color: var(--ink); font-weight: 600; }
.chosen span { overflow-wrap: anywhere; }
.chosen svg { color: var(--blue); }
.chosen button { display: grid; place-items: center; margin-left: auto; width: 32px; height: 32px; border: 0; border-radius: 8px; background: none; }
.chosen button:hover { background: var(--red-soft); }
@media (max-width: 480px) { .kinds { display: grid; grid-template-columns: repeat(3, auto); } .kinds button { justify-content: center; padding-inline: 6px; font-size: 13.5px; gap: 5px; } }
</style>
