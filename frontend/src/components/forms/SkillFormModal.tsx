import { useEffect, useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import Modal from '../ui/Modal'
import Input from '../ui/Input'
import Select from '../ui/Select'
import Button from '../ui/Button'
import { skillsApi, type StudentSkill } from '../../api/skills.api'
import { useToast } from '../../context/ToastContext'
import { parseApiError } from '../../utils/errors'

type Props = {
  open: boolean
  onClose: () => void
  type: 'offered' | 'wanted'
  /** When set, the modal edits this skill instead of adding a new one. */
  editing?: StudentSkill | null
}

export default function SkillFormModal({ open, onClose, type, editing }: Props) {
  const qc = useQueryClient()
  const { toast } = useToast()
  const offered = type === 'offered'
  const [name, setName] = useState('')
  const [categoryId, setCategoryId] = useState('')
  const [level, setLevel] = useState(3)
  const [notes, setNotes] = useState('')
  const [error, setError] = useState('')

  const categories = useQuery({ queryKey: ['categories'], queryFn: skillsApi.categories, enabled: open && !editing })

  // Reset the form whenever the modal opens (for a new skill or a different skill being edited).
  useEffect(() => {
    if (!open) return
    setError('')
    if (editing) {
      setName(editing.skill.name)
      setCategoryId(editing.skill.category?.id ?? '')
      setLevel(editing.proficiency_level)
      setNotes((offered ? editing.teaching_experience : editing.learning_objective) ?? '')
    } else {
      setName(''); setCategoryId(''); setLevel(3); setNotes('')
    }
  }, [open, editing, offered])

  const save = useMutation({
    mutationFn: () => {
      const text = notes.trim()
      if (editing) {
        return skillsApi.update(editing.id, {
          proficiency_level: level,
          ...(offered ? { teaching_experience: text } : { learning_objective: text }),
        })
      }
      return skillsApi.add({
        skill_name: name.trim(),
        skill_type: type,
        category_id: categoryId || null,
        proficiency_level: level,
        ...(offered ? { teaching_experience: text } : { learning_objective: text }),
      })
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['my-skills'] })
      toast('success', editing ? 'Skill updated' : 'Skill added')
      onClose()
    },
    onError: (e) => {
      const { message, fields } = parseApiError(e)
      setError(message || Object.values(fields)[0] || 'Could not save skill.')
    },
  })

  const title = editing ? `Edit ${editing.skill.name}` : offered ? 'Add a skill you can teach' : 'Add a skill you want to learn'

  return (
    <Modal open={open} onClose={onClose} title={title}>
      <div className="space-y-3">
        {!editing && (
          <>
            <Input label="Skill" value={name} onChange={(e) => setName(e.target.value)} placeholder="e.g. Python, Guitar, Figma" />
            <Select label="Category" value={categoryId} onChange={(e) => setCategoryId(e.target.value)}>
              <option value="">Select (optional)</option>
              {categories.data?.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
            </Select>
          </>
        )}
        <Select label={offered ? 'Your proficiency' : 'Current level'} value={level} onChange={(e) => setLevel(Number(e.target.value))}>
          {[1, 2, 3, 4, 5].map((n) => <option key={n} value={n}>{n} / 5</option>)}
        </Select>
        <Input label={offered ? 'Teaching experience (optional)' : 'Learning objective (optional)'} value={notes} onChange={(e) => setNotes(e.target.value)} />
        {error && <p className="text-sm text-red-600">{error}</p>}
        <div className="flex justify-end gap-2 pt-1">
          <Button variant="secondary" onClick={onClose}>Cancel</Button>
          <Button loading={save.isPending} disabled={!editing && !name.trim()} onClick={() => save.mutate()}>
            {editing ? 'Save changes' : 'Add skill'}
          </Button>
        </div>
      </div>
    </Modal>
  )
}
