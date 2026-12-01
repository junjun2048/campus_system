import axios from 'axios'
import { ElMessage } from 'element-plus'

const http = axios.create({ baseURL: '/api', timeout: 15000 })

function store() {
  return {
    access: localStorage.getItem('cw_access') || '',
    refresh: localStorage.getItem('cw_refresh') || '',
  }
}

export function setTokens(access, refresh) {
  if (access) localStorage.setItem('cw_access', access)
  if (refresh) localStorage.setItem('cw_refresh', refresh)
}
export function clearTokens() {
  localStorage.removeItem('cw_access')
  localStorage.removeItem('cw_refresh')
}

http.interceptors.request.use((config) => {
  const { access } = store()
  if (access) config.headers.Authorization = `Bearer ${access}`
  return config
})

let refreshing = null

async function doRefresh() {
  const { refresh } = store()
  if (!refresh) throw new Error('no refresh token')
  const resp = await axios.post('/api/auth/refresh', { refresh_token: refresh })
  const data = resp.data.data
  setTokens(data.access_token, data.refresh_token)
  return data.access_token
}

http.interceptors.response.use(
  (resp) => {
    const body = resp.data
    if (body && typeof body === 'object' && 'code' in body && body.code !== 0) {
      ElMessage.error(body.msg || '请求失败')
      return Promise.reject(new Error(body.msg))
    }
    return body?.data
  },
  async (error) => {
    const resp = error.response
    const body = resp?.data
    const original = error.config
    const authEndpoint = /^\/auth\/(login|refresh)$/.test(original?.url || '')
    if (resp && resp.status === 401 && !original._retried && !authEndpoint) {
      original._retried = true
      try {
        refreshing = refreshing || doRefresh()
        const token = await refreshing
        refreshing = null
        original.headers.Authorization = `Bearer ${token}`
        return http(original)
      } catch (e) {
        refreshing = null
        clearTokens()
        ElMessage.error('登录已失效，请重新登录')
        return Promise.reject(e)
      }
    }
    ElMessage.error(body?.msg || error.message || '网络错误')
    return Promise.reject(error)
  }
)

export default http
