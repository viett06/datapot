export const ROLE_LABELS = {
  assistant: 'Trợ giảng', lecturer: 'Giảng viên', marketing: 'Marketing', company: 'Nhân sự – Đào tạo',
}

export const CHANNELS = {
  web: 'Web Datapot', linkedin: 'LinkedIn', facebook: 'Facebook',
  internal: 'Trang nội bộ', teams: 'Teams', email: 'Email',
}

export const LEVELS = {
  blocked: { name: 'Không chia sẻ', note: 'Học viên vẫn xem được giá trị của bài và lời nhận xét, nhưng không đăng được.' },
  internal: { name: 'Chỉ trong công ty', note: 'Bài hiện ở trang nội bộ, chỉ người có link của công ty đọc được.' },
  public_review: { name: 'Công khai, công ty duyệt từng bài', note: 'Công ty duyệt trước, sau đó Marketing Datapot duyệt lên web.' },
  public: { name: 'Công khai, không cần công ty duyệt', note: 'Tên công ty và cụm từ riêng vẫn bị chặn. Marketing Datapot duyệt lên web.' },
}

export const POST_STATUS = {
  draft: 'Đang soạn', company_review: 'Chờ công ty duyệt', marketing_review: 'Chờ Marketing duyệt',
  changes_requested: 'Cần sửa', published: 'Đã đăng', withdrawn: 'Đã rút',
}

export const REASONS = {
  quality: 'Nội dung cần rõ hơn', data_leak: 'Lộ dữ liệu', company_policy: 'Không hợp quy định công ty',
}

export const PURPOSES = {
  career: { name: 'Tìm việc', note: 'Làm rõ năng lực' },
  tips: { name: 'Chia sẻ mẹo', note: 'Để người khác làm theo' },
  journey: { name: 'Ghi lại hành trình', note: 'Mình đã tiến bộ ra sao' },
}
export const TONES = { friendly: 'Gần gũi', professional: 'Chuyên nghiệp', concise: 'Ngắn gọn' }
export const REWRITES = { shorter: 'Ngắn hơn', warmer: 'Gần gũi hơn', professional: 'Chuyên nghiệp hơn', numbers: 'Thêm số liệu' }
// Chạm vào một đoạn thì hiện các lựa chọn này.
export const PARAGRAPH_REWRITES = { shorter: 'Ngắn hơn', warmer: 'Gần gũi hơn', reword: 'Viết cách khác' }

// Chặng của một bài nhìn từ phía học viên.
export const STUDENT_STEPS = [
  { key: 'submit', name: 'Nộp bài' },
  { key: 'value', name: 'AI phân tích' },
  { key: 'write', name: 'AI viết bài' },
  { key: 'review', name: 'Bạn duyệt' },
  { key: 'publish', name: 'Marketing duyệt' },
]

// Học viên mẫu ở trang đăng nhập, mỗi người ở một chặng khác nhau.
export const DEMO_STAGES = {
  empty: 'Chưa nộp bài', waiting: 'Đã nộp, chờ AI phân tích', ready: 'Đã phân tích, chờ viết bài',
  review: 'Đang chờ duyệt', published: 'Đã đăng, có phản hồi', blocked: 'Công ty chưa cho chia sẻ',
}

export const formatDate = (value) => new Date(value).toLocaleDateString('vi-VN', { day: '2-digit', month: '2-digit', year: 'numeric' })
