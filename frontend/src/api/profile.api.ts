import { api } from './axios'

export interface Profile {
  id: string; email: string; role: string; is_verified: boolean
  full_name: string; college_name: string; department: string
  graduation_year: number | null; bio: string; avatar_url: string | null
  college_preference: 'any' | 'same_college' | string; timezone: string
  avg_rating: number | string | null; review_count: number
  onboarding_completed: boolean
}

export interface PublicProfile {
  id: string; full_name: string; college_name: string; department: string
  graduation_year: number | null; bio: string; avatar_url: string | null
  avg_rating: number | string | null; review_count: number
}

export const profileApi = {
  me: () => api.get<Profile>('/profiles/me/').then((r) => r.data),
  update: (d: Partial<Profile>) => api.patch<Profile>('/profiles/me/', d).then((r) => r.data),
  uploadAvatar: (file: File) => {
    const form = new FormData()
    form.append('avatar', file)
    return api.post<Profile>('/profiles/me/avatar/', form).then((r) => r.data)
  },
  publicById: (id: string) => api.get<PublicProfile>(`/profiles/${id}/`).then((r) => r.data),
}
