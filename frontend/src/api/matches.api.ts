import { api } from './axios'

export interface MatchBreakdown {
  skill_compatibility: number
  availability: number
  proficiency: number
  college_compatibility: number
  reputation: number
}

export interface MatchStudent {
  id: string
  full_name: string
  college_name: string
  department?: string
  avatar_url: string | null
  avg_rating: number | string | null
  review_count?: number
}

export interface MatchItem {
  id?: string
  student: MatchStudent
  compatibility_score: number
  is_reciprocal: boolean
  matching_offered_skills: string[]
  matching_wanted_skills: string[]
  breakdown?: MatchBreakdown
}

export const matchesApi = {
  list: () =>
    api.get<MatchItem[] | { results: MatchItem[] }>('/matches/').then((r) =>
      Array.isArray(r.data) ? r.data : r.data.results ?? []
    ),
}
