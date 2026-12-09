import { api } from './axios'

export type RequestStatus = 'pending' | 'accepted' | 'rejected' | 'cancelled'

export interface RequestSkillEntry {
  skill_id: string
  skill_name?: string
  role: 'teach' | 'learn'
}

export interface ExchangeRequestUser {
  id: string
  full_name: string
  college_name?: string
  avatar_url?: string | null
}

export interface ExchangeRequest {
  id: string
  sender: ExchangeRequestUser
  receiver: ExchangeRequestUser
  message: string
  status: RequestStatus
  exchange_request_skills: RequestSkillEntry[]
  created_at: string
  updated_at?: string
}

export interface CreateExchangeRequest {
  receiver_id: string
  message: string
  exchange_request_skills: { skill_id: string; role: 'teach' | 'learn' }[]
}

export const requestsApi = {
  list: (params?: { box?: 'incoming' | 'outgoing'; status?: RequestStatus }) =>
    api.get<{ results: ExchangeRequest[] } | ExchangeRequest[]>('/requests/', { params }).then((r) =>
      Array.isArray(r.data) ? r.data : r.data.results ?? []
    ),
  create: (data: CreateExchangeRequest) =>
    api.post<ExchangeRequest>('/requests/', data).then((r) => r.data),
  action: (id: string, action: 'accept' | 'reject' | 'cancel') =>
    api.patch<ExchangeRequest>(`/requests/${id}/`, { action }).then((r) => r.data),
}
