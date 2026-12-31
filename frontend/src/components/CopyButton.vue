<script setup>
import { nextTick, ref } from 'vue'
import { Check } from '@lucide/vue'

defineOptions({ inheritAttrs: false })
// text có thể là hàm bất đồng bộ, ví dụ khi phải tạo link trước.
const props = defineProps({
  text: { type: [String, Function], required: true },
  // Trang mở ngay sau khi sao chép, để học viên chỉ còn việc dán.
  open: { type: String, default: '' },
})
const emit = defineEmits(['copied'])
const state = ref('')
const manual = ref('')
const dialog = ref(null)

async function copy() {
  const pending = Promise.resolve(typeof props.text === 'function' ? props.text() : props.text)
  try {
    // Safari chỉ cho ghi clipboard ngay trong cú bấm, nên đưa promise vào thay vì chờ xong mới ghi.
    const blob = pending.then((text) => new Blob([text], { type: 'text/plain' }))
    await navigator.clipboard.write([new ClipboardItem({ 'text/plain': blob })])
    state.value = 'done'
    if (props.open) window.open(props.open, '_blank', 'noopener')
  } catch {
    try {
      manual.value = await pending
      await nextTick()
      dialog.value.showModal()
      dialog.value.querySelector('textarea').select()
    } catch (problem) {
      state.value = 'failed'
      console.error(problem)
    }
  }
  if (state.value !== 'failed') emit('copied')
  setTimeout(() => { state.value = '' }, 2500)
}
</script>

<template>
  <button type="button" class="btn btn-sm" v-bind="$attrs" @click="copy">
    <template v-if="state === 'done'"><Check :size="16" /> Đã sao chép</template>
    <template v-else-if="state === 'failed'">Chưa lấy được, thử lại</template>
    <slot v-else />
  </button>
  <dialog ref="dialog" @close="manual = ''">
    <form method="dialog" class="stack">
      <h2>Sao chép nội dung này</h2>
      <p class="small muted">Trình duyệt không cho sao chép tự động. Phần chữ đã được chọn sẵn.</p>
      <textarea class="input" rows="8" readonly :value="manual" aria-label="Nội dung cần sao chép" />
      <a v-if="open" class="btn btn-line" :href="open" target="_blank" rel="noopener noreferrer">Mở nơi đăng</a>
      <button class="btn btn-primary">Xong</button>
    </form>
  </dialog>
</template>

<style scoped>
dialog { width: min(92vw, 520px); border: 0; border-radius: var(--radius-lg); padding: 24px; color: var(--text); text-align: left; }
dialog::backdrop { background: rgba(16, 27, 51, .5); }
</style>
