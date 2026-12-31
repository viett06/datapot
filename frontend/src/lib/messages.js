// Tin nhắn trợ giảng dán vào Zalo, Teams hoặc email cho học viên.
import { givenName } from './text.js'

export const studentLink = (origin, token) => `${origin}/chia-se#${encodeURIComponent(token)}`

export function inviteMessage({ project, invite, origin }) {
  const name = givenName(project.student_name)
  const opening = project.praise
    ? `Chào ${name}, ${project.praise.lecturer} có lời nhận xét cho bài cuối khóa của bạn: “${project.praise.text}”`
    : project.status === 'empty'
      ? `Chào ${name}, bạn nộp bài cuối khóa ở đây nhé.`
      : `Chào ${name}, bài cuối khóa của bạn đã có sẵn trên StudyCare.`
  return `${opening}

Mở link này, AI sẽ chỉ ra bài của bạn mạnh ở đâu, giúp được gì, rồi viết sẵn bài chia sẻ để bạn duyệt:
${studentLink(origin, invite.token)}

Lần sau vào lại: ${origin}/dang-nhap
Email: ${invite.email}
Mã đăng nhập: ${invite.code}

Link và mã dành riêng cho bạn, đừng chuyển tiếp nhé.`
}

export function feedbackMessage({ studentName, count, link }) {
  return `Chào ${givenName(studentName)}, bài bạn đăng vừa có thêm ${count} lượt lưu và lời cảm ơn. Xem tại đây nhé:\n${link}`
}
