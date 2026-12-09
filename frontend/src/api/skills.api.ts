import { api } from './axios'

export interface Category { id: string; name: string; slug: string; description: string }
export interface Skill { id: string; name: string; category: Category | null }
export interface StudentSkill {
  id: string
  skill: Skill
  skill_type: 'offered' | 'wanted'
  proficiency_level: number
  teaching_experience: string
  learning_objective: string
}
export interface NewSkill {
  skill_name: string
  skill_type: 'offered' | 'wanted'
  category_id?: string | null
  proficiency_level: number
  teaching_experience?: string
  learning_objective?: string
}

export const skillsApi = {
  categories: () => api.get<Category[]>('/skills/categories/').then((r) => r.data),
  mine: (type?: 'offered' | 'wanted') =>
    api.get<StudentSkill[]>('/skills/my/', { params: type ? { type } : {} }).then((r) => r.data),
  add: (d: NewSkill) => api.post<StudentSkill>('/skills/my/', d).then((r) => r.data),
  update: (id: string, d: Partial<Pick<StudentSkill, 'proficiency_level' | 'teaching_experience' | 'learning_objective'>>) =>
    api.patch<StudentSkill>(`/skills/my/${id}/`, d).then((r) => r.data),
  remove: (id: string) => api.delete(`/skills/my/${id}/`),
}
