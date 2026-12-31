// Ghép bài nộp vào form gửi lên: opening_url, closing_file, closing_text...
export const emptyWork = () => ({ kind: 'url', value: '' })

export function workForm(fields, works) {
  const form = new FormData()
  for (const [key, value] of Object.entries(fields)) form.append(key, value)
  for (const [part, { kind, value }] of Object.entries(works)) if (value) form.append(`${part}_${kind}`, value)
  return form
}
