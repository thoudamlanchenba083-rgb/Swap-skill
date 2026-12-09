import { api } from './axios'

export interface ReviewItem {
  id: string
  session_id?: string
  reviewer: { id: string; full_name: string; avatar_url?: string | null }
  reviewee: { id: string; full_name: string; avatar_url?: string | null }
  rating: number
  comment: string
  created_at: string
}

export interface CreateReviewPayload {
  session_id?: string
  reviewee_id: string
  rating: number
  comment: string
}

export const reviewsApi = {
  list: (params?: { box?: 'received' | 'submitted' }) =>
    api.get<{ results: ReviewItem[] } | ReviewItem[]>('/reviews/', { params }).then((r) =>
      Array.isArray(r.data) ? r.data : r.data.results ?? []
    ),
  create: (data: CreateReviewPayload) =>
    api.post<ReviewItem>('/reviews/', data).then((r) => r.data),
  report: (id: string, reason: string) =>
    api.post(`/reviews/${id}/report/`, { reason }).then((r) => r.data),
}
