// Mọi lời gọi API đi qua /gateway/ (Nginx hoặc Vite chuyển tiếp tới FastAPI).
import { readerToken, session, student } from './session.js'

export class ApiError extends Error {
  constructor(message, { status = 0, code = '', findings = [] } = {}) {
    super(message)
    Object.assign(this, { status, code, findings })
  }
}

// `as` cho biết đang gọi với tư cách nào: staff, student hay reader.
export async function api(method, path, { as = '', body, signal } = {}) {
  const headers = {}
  if (as === 'staff' && session.token) headers.Authorization = `Bearer ${session.token}`
  if (as === 'student') headers['X-Share-Token'] = student.token
  if (as === 'reader' && readerToken()) headers['X-Reader-Token'] = readerToken()
  const isForm = body instanceof FormData
  if (body && !isForm) headers['Content-Type'] = 'application/json'

  let response
  try {
    response = await fetch(`/gateway${path}`, { method, headers, body: isForm ? body : body && JSON.stringify(body), signal })
  } catch (error) {
    if (error.name === 'AbortError') throw error
    throw new ApiError('Không kết nối được máy chủ. Hãy kiểm tra mạng rồi thử lại.')
  }
  if (response.status === 204) return null
  const data = await response.json().catch(() => null)
  if (!response.ok) {
    if (as === 'staff' && response.status === 401) session.end(true)
    // 410: link hết hạn. Học viên vẫn vào lại được bằng email và mã.
    if (as === 'student' && [401, 410].includes(response.status)) student.end(data?.detail)
    throw new ApiError(data?.detail ?? 'Máy chủ gặp lỗi. Hãy thử lại sau ít phút.', { status: response.status, ...data })
  }
  return data
}
