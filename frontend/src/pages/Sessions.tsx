import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Calendar, CheckCircle2, Clock, Plus, XCircle } from 'lucide-react'
import { sessionsApi, type SessionMode } from '../api/sessions.api'
import { Button } from '../components/ui/Button'
import { Input } from '../components/ui/Input'
import { Select } from '../components/ui/Select'
import { Modal } from '../components/ui/Modal'
import { StatusBadge } from '../components/ui/StatusBadge'
import { Skeleton } from '../components/ui/Skeleton'

export default function Sessions() {
  const qc = useQueryClient()
  const [openModal, setOpenModal] = useState(false)
  const [skillName, setSkillName] = useState('')
  const [scheduledAt, setScheduledAt] = useState('')
  const [duration, setDuration] = useState('60')
  const [mode, setMode] = useState<SessionMode>('online')
  const [locationOrLink, setLocationOrLink] = useState('')

  const { data: sessions = [], isLoading } = useQuery({
    queryKey: ['sessions'],
    queryFn: () => sessionsApi.list(),
    retry: false,
  })

  const createMutation = useMutation({
    mutationFn: () =>
      sessionsApi.create({
        skill_name: skillName,
        scheduled_at: scheduledAt,
        duration_minutes: Number(duration),
        mode,
        meeting_link_or_location: locationOrLink,
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['sessions'] })
      setOpenModal(false)
      setSkillName('')
      setScheduledAt('')
      setLocationOrLink('')
    },
  })

  const updateMutation = useMutation({
    mutationFn: ({ id, action }: { id: string; action: 'confirm' | 'cancel' | 'complete' }) =>
      sessionsApi.update(id, { action }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['sessions'] }),
  })

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-[#0A0A0A]">Learning Sessions</h1>
          <p className="mt-1 text-sm text-[#52525B]">Book, confirm, complete, or cancel your skill exchange sessions.</p>
        </div>
        <Button onClick={() => setOpenModal(true)}>
          <Plus className="mr-1.5 h-4 w-4" /> Book Session
        </Button>
      </div>

      {isLoading ? (
        <div className="space-y-3">
          {[1, 2].map((i) => (
            <Skeleton key={i} className="h-24 w-full rounded-xl" />
          ))}
        </div>
      ) : sessions.length === 0 ? (
        <div className="rounded-xl border border-[#E5E7EB] bg-white p-10 text-center text-sm text-[#52525B]">
          No sessions scheduled yet. Click &ldquo;Book Session&rdquo; to schedule one.
        </div>
      ) : (
        <div className="space-y-3">
          {sessions.map((s) => (
            <div
              key={s.id}
              className="flex flex-col gap-4 rounded-xl border border-[#E5E7EB] bg-white p-5 sm:flex-row sm:items-center sm:justify-between"
            >
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <span className="font-semibold text-[#0A0A0A]">{s.skill_name}</span>
                  <StatusBadge status={s.status} />
                </div>
                <p className="text-sm text-[#52525B]">With {s.partner?.full_name || 'Peer'}</p>
                <div className="flex flex-wrap items-center gap-3 text-xs text-[#52525B]">
                  <span className="inline-flex items-center gap-1">
                    <Calendar className="h-3.5 w-3.5" /> {new Date(s.scheduled_at).toLocaleString()}
                  </span>
                  <span className="inline-flex items-center gap-1">
                    <Clock className="h-3.5 w-3.5" /> {s.duration_minutes} mins · {s.mode}
                  </span>
                </div>
              </div>
              <div className="flex flex-wrap gap-2">
                {s.status === 'scheduled' && (
                  <Button size="sm" onClick={() => updateMutation.mutate({ id: s.id, action: 'confirm' })}>
                    Confirm
                  </Button>
                )}
                {(s.status === 'scheduled' || s.status === 'confirmed') && (
                  <>
                    <Button size="sm" variant="secondary" onClick={() => updateMutation.mutate({ id: s.id, action: 'complete' })}>
                      <CheckCircle2 className="mr-1 h-3.5 w-3.5" /> Mark Complete
                    </Button>
                    <Button size="sm" variant="secondary" onClick={() => updateMutation.mutate({ id: s.id, action: 'cancel' })}>
                      <XCircle className="mr-1 h-3.5 w-3.5" /> Cancel
                    </Button>
                  </>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      <Modal open={openModal} onClose={() => setOpenModal(false)} title="Book a Learning Session">
        <div className="space-y-4">
          <Input placeholder="Skill name (e.g. Python, Figma)" value={skillName} onChange={(e) => setSkillName(e.target.value)} />
          <Input type="datetime-local" value={scheduledAt} onChange={(e) => setScheduledAt(e.target.value)} />
          <div className="grid grid-cols-2 gap-3">
            <Select value={duration} onChange={(e) => setDuration(e.target.value)}>
              <option value="30">30 minutes</option>
              <option value="45">45 minutes</option>
              <option value="60">60 minutes</option>
              <option value="90">90 minutes</option>
            </Select>
            <Select value={mode} onChange={(e) => setMode(e.target.value as SessionMode)}>
              <option value="online">Online</option>
              <option value="offline">Offline (In-person)</option>
            </Select>
          </div>
          <Input
            placeholder={mode === 'online' ? 'Meeting link (e.g. Google Meet URL)' : 'Campus location'}
            value={locationOrLink}
            onChange={(e) => setLocationOrLink(e.target.value)}
          />
          <div className="flex justify-end gap-2">
            <Button variant="secondary" onClick={() => setOpenModal(false)}>
              Cancel
            </Button>
            <Button onClick={() => createMutation.mutate()} disabled={!skillName || !scheduledAt || createMutation.isPending}>
              {createMutation.isPending ? 'Booking...' : 'Book Session'}
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  )
}
