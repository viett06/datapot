// Đếm thời gian học viên thật sự thao tác: dừng khi chuyển tab hoặc bỏ máy quá lâu.
const IDLE_LIMIT_MS = 30_000

export function createActiveTimer(now = () => performance.now()) {
  let total = 0
  let last = null

  function touch() {
    const current = now()
    if (last !== null) total += Math.min(current - last, IDLE_LIMIT_MS)
    last = current
  }

  return {
    touch,
    pause() {
      if (last !== null) touch()
      last = null
    },
    seconds() {
      return Math.round((total + (last === null ? 0 : Math.min(now() - last, IDLE_LIMIT_MS))) / 1000)
    },
  }
}
