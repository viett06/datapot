import assert from 'node:assert/strict'
import test from 'node:test'
import { createActiveTimer } from '../src/lib/active-time.js'
import { feedbackMessage, inviteMessage, studentLink } from '../src/lib/messages.js'
import { spanOf, splitFeatured } from '../src/lib/grid.js'
import { initials, markTerms, splitParagraphs } from '../src/lib/text.js'
import { emptyWork, workForm } from '../src/lib/work.js'

test('active time ignores long idle gaps and hidden tabs', () => {
  let clock = 0
  const timer = createActiveTimer(() => clock)
  timer.touch()
  clock = 10_000
  timer.touch()
  assert.equal(timer.seconds(), 10)
  clock = 200_000 // bỏ máy hơn 3 phút: chỉ tính tối đa 30 giây
  timer.touch()
  assert.equal(timer.seconds(), 40)
  timer.pause()
  clock = 900_000 // chuyển tab
  assert.equal(timer.seconds(), 40)
  timer.touch()
  clock = 905_000
  assert.equal(timer.seconds(), 45)
})

test('the student link keeps its token after the hash so servers never see it', () => {
  const url = new URL(studentLink('https://datapot.test', 'a_b-c'))
  assert.equal(url.pathname, '/chia-se')
  assert.equal(url.search, '')
  assert.equal(url.hash, '#a_b-c')
})

test('the invitation opens straight to the work and carries what is needed to come back', () => {
  const invite = { token: 'abc', email: 'lan@example.test', code: 'K7QM-2XPA' }
  const write = (project) => inviteMessage({ project: { student_name: 'Nguyễn Ngọc Lan', praise: null, status: 'waiting', ...project }, invite, origin: 'https://x.test' })
  assert.match(write({}), /^Chào Lan, bài cuối khóa của bạn đã có sẵn/)
  assert.match(write({ status: 'empty' }), /^Chào Lan, bạn nộp bài cuối khóa ở đây/)
  assert.match(write({ status: 'ready', praise: { text: 'Tách giá vốn rất rõ.', lecturer: 'Vũ Hoàng Nam' } }), /^Chào Lan, Vũ Hoàng Nam .*“Tách giá vốn rất rõ\.”/)
  for (const part of ['https://x.test/chia-se#abc', 'https://x.test/dang-nhap', 'lan@example.test', 'K7QM-2XPA']) assert.ok(write({}).includes(part))
  assert.doesNotMatch(write({}), /null|undefined/)
  assert.match(feedbackMessage({ studentName: 'Trần Minh Khôi', count: 3, link: 'https://x.test' }), /^Chào Khôi, .* 3 lượt/)
})

test('every row of the story grid is full, whatever the number of stories', () => {
  for (let count = 1; count <= 14; count += 1) {
    let column = 0
    for (let index = 0; index < count; index += 1) {
      column += spanOf(index, count)
      assert.ok(column <= 6, `${count} bài: bài ${index + 1} tràn hàng`)
      column %= 6
    }
    assert.equal(column, 0, `${count} bài: hàng cuối còn chỗ trống`)
  }
  const stories = [{ saves: 1 }, { saves: 9 }, { saves: 2 }, { saves: 9 }]
  assert.equal(splitFeatured(stories).featured, stories[1])
  assert.equal(splitFeatured(stories).rest.length, 3)
  assert.equal(splitFeatured(stories.slice(0, 3)).featured, null)
})

test('only the chosen way of handing in work is sent', () => {
  const form = workForm({ title: 'Bài' }, { closing: { kind: 'text', value: 'nội dung' }, opening: emptyWork() })
  assert.deepEqual([...form.entries()], [['title', 'Bài'], ['closing_text', 'nội dung']])
})

test('đoạn văn được tách giống máy chủ, cụm cần xem được đánh dấu đúng chỗ', () => {
  assert.deepEqual(splitParagraphs('Một\nhai.\n\n \nBa.\n\n'), ['Một\nhai.', 'Ba.'])
  assert.deepEqual(markTerms('Tăng 250% và 250% nữa', ['250%']).filter((piece) => piece.flagged).length, 2)
  assert.equal(markTerms('Gọi 0912 nhé', ['0912', '']).map((piece) => piece.text).join(''), 'Gọi 0912 nhé')
})

test('chữ cái đại diện lấy từ tên đệm và tên', () => {
  assert.equal(initials('Hoàng Gia Huy'), 'GH')
  assert.equal(initials(' đăng '), 'Đ')
})
