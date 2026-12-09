import { api } from './axios'

export interface DiscoverSkill {
  id: string
  skill: { id: string; name: string; category?: { id: string; name: string; slug: string } | null }
  skill_type: 'offered' | 'wanted'
  proficiency_level: number
}

export interface DiscoverStudent {
  id: string
  full_name: string
  college_name: string
  department: string
  graduation_year: number | null
  bio: string
  avatar_url: string | null
  avg_rating: number | string | null
  review_count: number
  offered_skills?: DiscoverSkill[]
  wanted_skills?: DiscoverSkill[]
}

export interface DiscoverParams {
  search?: string
  category?: string
  proficiency?: number | string
  college?: string
  sort?: string
  page?: number
}

export interface PaginatedResponse<T> {
  count: number
  next: string | null
  previous: string | null
  results: T[]
}

export const discoveryApi = {
  list: (params: DiscoverParams = {}) =>
    api.get<PaginatedResponse<DiscoverStudent> | DiscoverStudent[]>('/discover/', { params }).then((r) => {
      if (Array.isArray(r.data)) {
        return { count: r.data.length, next: null, previous: null, results: r.data }
      }
      return r.data
    }),
}
