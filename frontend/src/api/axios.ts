import axios, { AxiosError, type InternalAxiosRequestConfig } from 'axios'

const BASE = import.meta.env.VITE_API_URL as string

export const tokens = {
  get access() { return localStorage.getItem('access') },
  get refresh() { return localStorage.getItem('refresh') },
  set(access: string, refresh?: string) {
    localStorage.setItem('access', access)
    if (refresh) localStorage.setItem('refresh', refresh) // backend rotates refresh tokens
  },
  clear() {
    localStorage.removeItem('access')
    localStorage.removeItem('refresh')
  },
}

export const api = axios.create({ baseURL: BASE })

api.interceptors.request.use((config) => {
  if (tokens.access) config.headers.Authorization = `Bearer ${tokens.access}`
  return config
})

// Silent refresh on 401: access token lives 15 min, refresh 7 days.
let refreshing: Promise<string> | null = null

api.interceptors.response.use(
  (r) => r,
  async (error: AxiosError) => {
    const original = error.config as (InternalAxiosRequestConfig & { _retry?: boolean }) | undefined
    const isAuthCall = original?.url?.includes('/auth/')
    if (error.response?.status === 401 && original && !original._retry && !isAuthCall && tokens.refresh) {
      original._retry = true
      try {
        refreshing ??= axios
          .post(`${BASE}/auth/token/refresh/`, { refresh: tokens.refresh })
          .then((res) => {
            tokens.set(res.data.access, res.data.refresh)
            return res.data.access as string
          })
          .finally(() => { refreshing = null })
        const access = await refreshing
        original.headers.Authorization = `Bearer ${access}`
        return api(original)
      } catch {
        tokens.clear()
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  },
)
