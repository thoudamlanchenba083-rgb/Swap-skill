import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Trash2 } from 'lucide-react'
import { skillsApi } from '../../api/skills.api'
import Input from '../ui/Input'
import Select from '../ui/Select'
import Button from '../ui/Button'
import { useToast } from '../../context/ToastContext'
import { parseApiError } from '../../utils/errors'

export default function SkillStep({ type }: { type: 'offered' | 'wanted' }) {
  const qc = useQueryClient()
  const { toast } = useToast()
  const offered = type === 'offered'
  const [name, setName] = useState('')
  const [categoryId, setCategoryId] = useState('')
  const [level, setLevel] = useState(3)
  const [notes, setNotes] = useState('')
  const [error, setError] = useState('')

  const categories = useQuery({ queryKey: ['categories'], queryFn: skillsApi.categories })
  const mine = useQuery({ queryKey: ['my-skills', type], queryFn: () => skillsApi.mine(type) })

  const add = useMutation({
    mutationFn: () => skillsApi.add({
      skill_name: name.trim(),
      skill_type: type,
      category_id: categoryId || null,
      proficiency_level: level,
      ...(offered ? { teaching_experience: notes.trim() } : { learning_objective: notes.trim() }),
    }),
    onSuccess: () => {
      setName(''); setNotes(''); setError('')
      qc.invalidateQueries({ queryKey: ['my-skills'] })
    },
    onError: (e) => {
      const { message, fields } = parseApiError(e)
      setError(message || Object.values(fields)[0] || 'Could not add skill.')
    },
  })

  const remove = useMutation({
    mutationFn: skillsApi.remove,
    onSuccess: () => qc.invalidateQueries({ queryKey: ['my-skills'] }),
    onError: () => toast('error', 'Could not remove skill'),
  })

  return (
    <div className="space-y-5">
      <div className="space-y-3 rounded-xl border border-border p-4">
        <Input label={offered ? 'Skill you can teach' : 'Skill you want to learn'} value={name}
          onChange={(e) => setName(e.target.value)} placeholder="e.g. Python, Guitar, Figma" />
        <div className="grid gap-3 sm:grid-cols-2">
          <Select label="Category" value={categoryId} onChange={(e) => setCategoryId(e.target.value)}>
            <option value="">Select (optional)</option>
            {categories.data?.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </Select>
          <Select label={offered ? 'Your proficiency' : 'Current level'} value={level} onChange={(e) => setLevel(Number(e.target.value))}>
            {[1, 2, 3, 4, 5].map((n) => <option key={n} value={n}>{n} / 5</option>)}
          </Select>
        </div>
        <Input label={offered ? 'Teaching experience (optional)' : 'Learning objective (optional)'} value={notes}
          onChange={(e) => setNotes(e.target.value)} />
        {error && <p className="text-sm text-red-600">{error}</p>}
        <Button type="button" variant="secondary" loading={add.isPending} disabled={!name.trim()} onClick={() => add.mutate()}>Add skill</Button>
      </div>

      <ul className="space-y-2">
        {mine.data?.map((s) => (
          <li key={s.id} className="flex items-center justify-between rounded-lg border border-border bg-white px-3 py-2 text-sm">
            <span><span className="font-medium">{s.skill.name}</span>{s.skill.category && <span className="text-muted"> · {s.skill.category.name}</span>} · level {s.proficiency_level}</span>
            <button type="button" aria-label={`Remove ${s.skill.name}`} onClick={() => remove.mutate(s.id)} className="rounded p-1 text-muted hover:bg-zinc-100"><Trash2 className="h-4 w-4" /></button>
          </li>
        ))}
        {mine.data?.length === 0 && <li className="text-sm text-muted">No skills added yet. Add at least one to continue.</li>}
      </ul>
    </div>
  )
}
