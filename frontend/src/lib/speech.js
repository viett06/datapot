// Nói thay vì gõ, dùng nhận dạng giọng nói có sẵn của trình duyệt (Chrome, Edge, Safari).
const Recognition = () => globalThis.SpeechRecognition ?? globalThis.webkitSpeechRecognition

export const canDictate = () => Boolean(Recognition())

export function dictate({ onText, onEnd }) {
  const recognition = new (Recognition())()
  recognition.lang = 'vi-VN'
  recognition.continuous = true
  recognition.interimResults = true
  recognition.onresult = (event) => onText([...event.results].map((result) => result[0].transcript.trim()).join(' '))
  let problem = ''
  recognition.onerror = (event) => {
    if (event.error === 'not-allowed') problem = 'Trình duyệt chưa được phép dùng micro.'
    else if (event.error !== 'aborted' && event.error !== 'no-speech') problem = 'Chưa nghe được. Bạn gõ giúp nhé.'
  }
  recognition.onend = () => onEnd(problem)
  recognition.start()
  return () => recognition.stop()
}
