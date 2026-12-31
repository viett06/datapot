// Ô soạn cao theo nội dung, để cuộn trang trên điện thoại không bị mắc trong ô.
function fit(element) {
  element.style.height = 'auto'
  element.style.height = `${element.scrollHeight}px`
}

export const vAutosize = { mounted: fit, updated: fit }
