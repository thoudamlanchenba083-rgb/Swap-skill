import { api } from './axios'

export interface AuthUser { id: string; email: string; role: string; is_verified: boolean }
export interface LoginResponse { access: string; refresh: string; user: AuthUser }

export const authApi = {
  register: (d: { email: string; password: string; full_name: string }) =>
    api.post<{ id: string; email: string; detail: string }>('/auth/register/', d).then((r) => r.data),
  verifyEmail: (token: string) => api.post('/auth/verify-email/', { token }).then((r) => r.data),
  login: (email: string, password: string) =>
    api.post<LoginResponse>('/auth/login/', { email, password }).then((r) => r.data),
  logout: (refresh: string) => api.post('/auth/logout/', { refresh }),
}
