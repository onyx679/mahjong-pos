import axios from 'axios'
import { ElMessage } from 'element-plus'

const api = axios.create({
    baseURL: '/api',
    timeout: 10000
})

// 响应拦截器：统一处理报错
api.interceptors.response.use(
    (response) => response.data,
    (error) => {
        const detail = error.response?.data?.detail || '服务器开小差了'
        ElMessage.error(detail)
        return Promise.reject(error)
    }
)

export default api
