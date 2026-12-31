import { reactive } from 'vue'
import { api } from './api.js'

export const systemStatus = reactive({ ai: '', ai_source: '', demo: false })
api('GET', '/status').then((status) => Object.assign(systemStatus, status), () => { /* trang vẫn dùng được khi thiếu thông tin này */ })
