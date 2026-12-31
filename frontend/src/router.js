import { watch } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import { session, student, tokenIn } from './session.js'

const staffPage = (path, title, roles, component) => ({ path, component, meta: { title, roles, layout: 'staff' } })

const routes = [
  { path: '/', redirect: '/cau-chuyen' },
  { path: '/cau-chuyen', component: () => import('./pages/StoriesPage.vue'), meta: { title: 'Câu chuyện học viên' } },
  { path: '/cau-chuyen/:slug', component: () => import('./pages/StoryPage.vue'), meta: { title: 'Câu chuyện học viên' } },
  { path: '/ho-so/:slug', component: () => import('./pages/ProfilePage.vue'), meta: { title: 'Hồ sơ học viên' } },
  { path: '/noi-bo', component: () => import('./pages/StoriesPage.vue'), meta: { title: 'Chia sẻ nội bộ', reader: true } },
  { path: '/noi-bo/:slug', component: () => import('./pages/StoryPage.vue'), meta: { title: 'Chia sẻ nội bộ', reader: true } },
  { path: '/dang-nhap', component: () => import('./pages/LoginPage.vue'), meta: { title: 'Đăng nhập', layout: 'bare' } },
  { path: '/quan-ly', redirect: (to) => ({ path: '/dang-nhap', query: { ...to.query, vai: 'datapot' } }) },
  // Link trợ giảng gửi: cất mã vào phiên rồi bỏ khỏi thanh địa chỉ, để không lộ khi chia sẻ màn hình.
  { path: '/chia-se', redirect: (to) => {
    const token = tokenIn(to.hash)
    if (token) student.begin({ token })
    return { path: '/hoc-vien', query: {}, hash: '' }
  } },
  { path: '/hoc-vien', component: () => import('./pages/StudentPage.vue'), meta: { title: 'Bài của bạn', layout: 'student', student: true } },
  staffPage('/quan-ly/lop', 'Lớp học', ['assistant', 'lecturer'], () => import('./pages/ClassesPage.vue')),
  staffPage('/quan-ly/lop/:id', 'Lớp học', ['assistant', 'lecturer'], () => import('./pages/ClassPage.vue')),
  { ...staffPage('/quan-ly/lop/:id/chieu', 'Lời nhận xét', ['assistant', 'lecturer'], () => import('./pages/PresentPage.vue')),
    meta: { title: 'Lời nhận xét', roles: ['assistant', 'lecturer'], layout: 'bare' } },
  staffPage('/quan-ly/duyet', 'Duyệt bài', ['marketing', 'company'], () => import('./pages/ReviewsPage.vue')),
  staffPage('/quan-ly/cong-ty', 'Mức chia sẻ', ['company'], () => import('./pages/CompanyPage.vue')),
  staffPage('/quan-ly/ket-qua', 'Kết quả', ['marketing', 'assistant'], () => import('./pages/MetricsPage.vue')),
  { path: '/:rest(.*)*', component: () => import('./pages/NotFoundPage.vue'), meta: { title: 'Không tìm thấy trang' } },
]

export const HOME = { assistant: '/quan-ly/lop', lecturer: '/quan-ly/lop', marketing: '/quan-ly/duyet', company: '/quan-ly/cong-ty' }

export const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: (to, from, saved) => saved ?? (to.path === from.path ? undefined : { top: 0 }),
})

router.beforeEach((to) => {
  if (to.meta.student && !student.token) return '/dang-nhap'
  if (!to.meta.roles) return true
  if (!session.staff) return { path: '/dang-nhap', query: { vai: 'datapot', tiep: to.fullPath } }
  return to.meta.roles.includes(session.staff.role) || HOME[session.staff.role]
})
router.afterEach((to) => { document.title = `${to.meta.title} | Datapot` })

// Phiên hết hạn thì sau khi đăng nhập lại quay về nơi đang xem; tự đăng xuất thì không.
watch(() => session.staff, (staff) => {
  const current = router.currentRoute.value
  if (!staff && current.meta.roles) router.push({ path: '/dang-nhap', query: { vai: 'datapot', ...(session.expired && { tiep: current.fullPath }) } })
})
watch(() => student.token, (token) => { if (!token && router.currentRoute.value.meta.student) router.push('/dang-nhap') })
