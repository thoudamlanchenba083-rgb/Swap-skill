import { api } from './axios'

export type SessionStatus = 'scheduled' | 'confirmed' | 'completed' | 'cancelled'
export type SessionMode = 'online' | 'offline'

export interface LearningSession {
  id: string
  exchange_request_id?: string
  partner: {
    id: string
    full_name: string
    college_name?: string
    avatar_url?: string | null
  }
  skill_name: string
  scheduled_at: string
  duration_minutes: number
  mode: SessionMode
  meeting_link_or_location?: string
  status: SessionStatus
  notes?: string
}

export interface CreateSessionPayload {
  exchange_request_id?: string
  partner_id?: string
  skill_name: string
  scheduled_at: string
  duration_minutes: number
  mode: SessionMode
  meeting_link_or_location?: string
  notes?: string
}

export const sessionsApi = {
  list: (params?: { status?: SessionStatus }) =>
    api.get<{ results: LearningSession[] } | LearningSession[]>('/sessions/', { params }).then((r) =>
      Array.isArray(r.data) ? r.data : r.data.results ?? []
    ),
  create: (data: CreateSessionPayload) =>
    api.post<LearningSession>('/sessions/', data).then((r) => r.data),
  update: (id: string, data: Partial<LearningSession> & { action?: 'confirm' | 'reschedule' | 'cancel' | 'complete' }) =>
    api.patch<LearningSession>(`/sessions/${id}/`, data).then((r) => r.data),
}
