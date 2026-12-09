import { api } from './axios'

export interface Profile {
  id: string; email: string; role: string; is_verified: boolean
  full_name: string; college_name: string; department: string
  graduation_year: number | null; bio: string; avatar_url: string | null
  college_preference: string; timezone: string
  avg_rating: number | null; review_count: number
  onboarding_completed: boolean
}

export const profileApi = {
  me: () => api.get<Profile>('/profiles/me/').then((r) => r.data),
  update: (d: Partial<Profile>) => api.patch<Profile>('/profiles/me/', d).then((r) => r.data),
}
