import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Pencil, Plus, Trash2 } from 'lucide-react'
import { skillsApi, type StudentSkill } from '../api/skills.api'
import Button from '../components/ui/Button'
import Modal from '../components/ui/Modal'
import Skeleton from '../components/ui/Skeleton'
import EmptyState from '../components/common/EmptyState'
import SkillFormModal from '../components/forms/SkillFormModal'
import { useToast } from '../context/ToastContext'

type Tab = 'offered' | 'wanted'

function Level({ value }: { value: number }) {
  return (
    <span className="inline-flex gap-0.5" aria-label={`Level ${value} of 5`}>
      {[1, 2, 3, 4, 5].map((n) => (
        <span key={n} className={`h-1.5 w-4 rounded-full ${n <= value ? 'bg-brand' : 'bg-zinc-200'}`} />
      ))}
    </span>
  )
}

export default function MySkills() {
  const qc = useQueryClient()
  const { toast } = useToast()
  const [tab, setTab] = useState<Tab>('offered')
  const [adding, setAdding] = useState(false)
  const [editing, setEditing] = useState<StudentSkill | null>(null)
  const [deleting, setDeleting] = useState<StudentSkill | null>(null)

  const skills = useQuery({ queryKey: ['my-skills', tab], queryFn: () => skillsApi.mine(tab) })
  const offeredCount = useQuery({ queryKey: ['my-skills', 'offered'], queryFn: () => skillsApi.mine('offered') })
  const wantedCount = useQuery({ queryKey: ['my-skills', 'wanted'], queryFn: () => skillsApi.mine('wanted') })

  const remove = useMutation({
    mutationFn: (id: string) => skillsApi.remove(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['my-skills'] })
      toast('success', 'Skill removed')
      setDeleting(null)
    },
    onError: () => toast('error', 'Could not remove skill'),
  })

  const offered = tab === 'offered'
  const tabs: { key: Tab; label: string; count?: number }[] = [
    { key: 'offered', label: 'I can teach', count: offeredCount.data?.length },
    { key: 'wanted', label: 'I want to learn', count: wantedCount.data?.length },
  ]

  return (
    <div className="mx-auto max-w-3xl space-y-6 p-4 md:p-8">
      <div className="flex items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold">My Skills</h1>
          <p className="text-sm text-muted">Matches are built from what you teach and what you want to learn.</p>
        </div>
        <Button onClick={() => setAdding(true)}><Plus className="h-4 w-4" /> Add skill</Button>
      </div>

      <div role="tablist" className="flex gap-2 border-b border-border">
        {tabs.map((t) => (
          <button key={t.key} role="tab" aria-selected={tab === t.key} onClick={() => setTab(t.key)}
            className={`-mb-px border-b-2 px-3 py-2 text-sm font-medium ${tab === t.key ? 'border-brand text-brand' : 'border-transparent text-muted hover:text-brand'}`}>
            {t.label}{t.count !== undefined && <span className="ml-1.5 rounded-full bg-zinc-200 px-2 py-0.5 text-xs">{t.count}</span>}
          </button>
        ))}
      </div>

      {skills.isLoading && <div className="space-y-3">{[0, 1, 2].map((i) => <Skeleton key={i} className="h-20" />)}</div>}

      {skills.isError && <EmptyState title="Could not load your skills" description="Check that the backend is running, then try again."
        action={<Button variant="secondary" onClick={() => skills.refetch()}>Retry</Button>} />}

      {skills.data?.length === 0 && (
        <EmptyState
          title={offered ? 'No teaching skills yet' : 'No learning goals yet'}
          description={offered ? 'Add skills you can teach so others can find you.' : 'Add skills you want to learn to get matched with teachers.'}
          action={<Button onClick={() => setAdding(true)}>Add skill</Button>} />
      )}

      <ul className="space-y-3">
        {skills.data?.map((s) => {
          const note = offered ? s.teaching_experience : s.learning_objective
          return (
            <li key={s.id} className="flex items-start justify-between gap-3 rounded-2xl border border-border bg-white p-4">
              <div className="min-w-0 space-y-1.5">
                <div className="flex flex-wrap items-center gap-2">
                  <p className="font-medium">{s.skill.name}</p>
                  {s.skill.category && <span className="rounded-full bg-zinc-100 px-2 py-0.5 text-xs text-muted">{s.skill.category.name}</span>}
                </div>
                <Level value={s.proficiency_level} />
                {note && <p className="text-sm text-muted">{note}</p>}
              </div>
              <div className="flex shrink-0 gap-1">
                <button aria-label={`Edit ${s.skill.name}`} onClick={() => setEditing(s)} className="rounded-lg p-2 text-muted hover:bg-zinc-100"><Pencil className="h-4 w-4" /></button>
                <button aria-label={`Remove ${s.skill.name}`} onClick={() => setDeleting(s)} className="rounded-lg p-2 text-muted hover:bg-zinc-100"><Trash2 className="h-4 w-4" /></button>
              </div>
            </li>
          )
        })}
      </ul>

      <SkillFormModal open={adding} onClose={() => setAdding(false)} type={tab} />
      <SkillFormModal open={!!editing} onClose={() => setEditing(null)} type={tab} editing={editing} />

      <Modal open={!!deleting} onClose={() => setDeleting(null)} title="Remove skill?">
        <p className="text-sm text-muted">
          Remove <span className="font-medium text-brand">{deleting?.skill.name}</span> from your list? This changes your matches.
        </p>
        <div className="mt-5 flex justify-end gap-2">
          <Button variant="secondary" onClick={() => setDeleting(null)}>Cancel</Button>
          <Button variant="danger" loading={remove.isPending} onClick={() => deleting && remove.mutate(deleting.id)}>Remove</Button>
        </div>
      </Modal>
    </div>
  )
}
