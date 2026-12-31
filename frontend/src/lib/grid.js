// Lưới 6 cột mà hàng cuối luôn đầy: dư 2 bài thì chia đôi, dư 1 bài thì bốn bài cuối xếp 2 × 2.
export function spanOf(index, count) {
  const wide = count % 3 === 1 ? Math.min(4, count) : count % 3
  if (count === 1) return 6
  return index >= count - wide ? 3 : 2
}

// Đủ bài để xếp phần còn lại thành hàng đầy thì chọn một bài làm bài nổi bật.
export function splitFeatured(stories) {
  if (stories.length !== 1 && stories.length < 4) return { featured: null, rest: stories }
  const featured = stories.reduce((best, story) => (story.saves > best.saves ? story : best))
  return { featured, rest: stories.filter((story) => story !== featured) }
}
