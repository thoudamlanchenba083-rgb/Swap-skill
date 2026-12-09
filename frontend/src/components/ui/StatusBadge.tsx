const styles: Record<string, string> = {
  pending: 'bg-amber-100 text-amber-800',
  accepted: 'bg-green-100 text-green-800',
  rejected: 'bg-red-100 text-red-800',
  cancelled: 'bg-zinc-200 text-zinc-700',
  scheduled: 'bg-blue-100 text-blue-800',
  completed: 'bg-emerald-100 text-emerald-800',
}

export function StatusBadge({ status }: { status: string }) {
  const key = status.toLowerCase()
  return (
    <span className={`inline-block rounded-full px-2.5 py-0.5 text-xs font-medium capitalize ${styles[key] ?? 'bg-zinc-100 text-zinc-700'}`}>
      {status}
    </span>
  )
}

export default StatusBadge
