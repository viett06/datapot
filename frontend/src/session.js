import { reactive } from 'vue'

function restore(key) {
  try {
    return JSON.parse(sessionStorage.getItem(key)) ?? {}
  } catch {
    return {}
  }
}

// sessionStorage giữ phiên riêng cho từng tab, nên mở được nhiều vai trò cùng lúc khi trình diễn.
const STAFF = 'studycare.staff'
export const session = reactive({
  token: '',
  staff: null,
  expired: false,
  ...restore(STAFF),
  begin({ token, staff }) {
    Object.assign(this, { token, staff, expired: false })
    sessionStorage.setItem(STAFF, JSON.stringify({ token, staff }))
  },
  end(expired = false) {
    Object.assign(this, { token: '', staff: null, expired })
    sessionStorage.removeItem(STAFF)
  },
})

const STUDENT = 'studycare.student'
export const student = reactive({
  token: '',
  name: '',
  notice: '', // vì sao phải đăng nhập lại
  ...restore(STUDENT),
  begin({ token, name = '' }) {
    Object.assign(this, { token, name, notice: '' })
    sessionStorage.setItem(STUDENT, JSON.stringify({ token, name }))
  },
  end(notice = '') {
    Object.assign(this, { token: '', name: '', notice })
    sessionStorage.removeItem(STUDENT)
  },
})

// Mã nằm sau dấu # nên trình duyệt không gửi lên máy chủ và không lọt vào log.
export function tokenIn(hash) {
  try {
    return decodeURIComponent(hash.slice(1))
  } catch {
    return ''
  }
}
export const readerToken = () => (location.pathname.startsWith('/noi-bo') ? tokenIn(location.hash) : '')

export function visitorId() {
  const key = 'studycare.visitor'
  let id = localStorage.getItem(key)
  if (!id) {
    // randomUUID chỉ có trên HTTPS/localhost; tự ghép từ getRandomValues khi thiếu.
    id = crypto.randomUUID?.() ?? '10000000-1000-4000-8000-100000000000'.replace(/[018]/g, (digit) =>
      (digit ^ (crypto.getRandomValues(new Uint8Array(1))[0] & (15 >> (digit / 4)))).toString(16))
    localStorage.setItem(key, id)
  }
  return id
}
