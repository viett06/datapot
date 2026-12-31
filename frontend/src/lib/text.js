// Cùng luật với app/services/text.py: số thứ tự đoạn phải khớp giữa giao diện và máy chủ.
export const splitParagraphs = (body) => body.split(/\n\s*\n/).map((part) => part.trim()).filter(Boolean)

// Tách một đoạn thành các mẩu, đánh dấu những cụm cần xem lại.
export function markTerms(text, terms) {
  const pieces = []
  let rest = text
  while (rest) {
    const next = terms.filter(Boolean).map((term) => [rest.indexOf(term), term]).filter(([at]) => at >= 0)
      .sort((a, b) => a[0] - b[0] || b[1].length - a[1].length)[0]
    if (!next) break
    const [at, term] = next
    if (at) pieces.push({ text: rest.slice(0, at), flagged: false })
    pieces.push({ text: term, flagged: true })
    rest = rest.slice(at + term.length)
  }
  if (rest) pieces.push({ text: rest, flagged: false })
  return pieces
}

export const givenName = (fullName) => fullName.trim().split(/\s+/).at(-1)

// Chữ cái đầu của tên đệm và tên, ví dụ "Hoàng Gia Huy" thành "GH".
export const initials = (fullName) => fullName.trim().split(/\s+/).slice(-2).map((part) => part[0]).join('').toLocaleUpperCase('vi')
