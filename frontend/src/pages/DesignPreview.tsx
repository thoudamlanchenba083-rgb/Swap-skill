import { useState } from 'react'
import Button from '../components/ui/Button'
import Input from '../components/ui/Input'
import Select from '../components/ui/Select'
import Modal from '../components/ui/Modal'
import StatusBadge from '../components/ui/StatusBadge'
import UserAvatar from '../components/ui/UserAvatar'
import Skeleton from '../components/ui/Skeleton'
import EmptyState from '../components/common/EmptyState'
import { useToast } from '../context/ToastContext'

// Temporary page to eyeball the design system. Remove before release.
export default function DesignPreview() {
  const [open, setOpen] = useState(false)
  const { toast } = useToast()
  return (
    <div className="max-w-2xl space-y-6">
      <h1 className="text-2xl font-semibold">Design preview</h1>
      <div className="flex flex-wrap gap-2">
        <Button>Primary</Button><Button variant="secondary">Secondary</Button>
        <Button variant="ghost">Ghost</Button><Button variant="danger">Danger</Button><Button loading>Loading</Button>
      </div>
      <div className="grid gap-3 sm:grid-cols-2">
        <Input label="Email" placeholder="you@college.edu" />
        <Input label="With error" error="This field is required" />
        <Select label="Proficiency"><option>1</option><option>2</option></Select>
      </div>
      <div className="flex items-center gap-3">
        <UserAvatar name="Asha Rao" /><StatusBadge status="pending" /><StatusBadge status="accepted" />
        <StatusBadge status="rejected" /><StatusBadge status="cancelled" />
      </div>
      <div className="flex gap-2"><Button onClick={() => setOpen(true)}>Open modal</Button>
        <Button variant="secondary" onClick={() => toast('success', 'Saved!')}>Toast</Button></div>
      <Skeleton className="h-10 w-full" />
      <EmptyState title="Nothing here yet" description="Empty states look like this." />
      <Modal open={open} onClose={() => setOpen(false)} title="Example modal"><p className="text-sm text-muted">Press Esc or click outside to close.</p></Modal>
    </div>
  )
}
