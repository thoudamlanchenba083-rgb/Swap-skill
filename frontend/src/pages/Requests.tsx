import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { Check, X, Ban } from 'lucide-react'
import { requestsApi, type RequestStatus } from '../api/requests.api'
import { Button } from '../components/ui/Button'
import { StatusBadge } from '../components/ui/StatusBadge'
import { Skeleton } from '../components/ui/Skeleton'

export default function Requests() {
  const qc = useQueryClient()
  const [box, setBox] = useState<'incoming' | 'outgoing'>('incoming')
  const [statusFilter, setStatusFilter] = useState<RequestStatus | ''>('')

  const { data: requests = [], isLoading } = useQuery({
    queryKey: ['requests', box, statusFilter],
    queryFn: () =>
      requestsApi.list({
        box,
        status: statusFilter || undefined,
      }),
  })

  const actionMutation = useMutation({
    mutationFn: ({ id, action }: { id: string; action: 'accept' | 'reject' | 'cancel' }) =>
      requestsApi.action(id, action),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['requests'] })
    },
  })

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-[#0A0A0A]">Exchange Requests</h1>
          <p className="mt-1 text-sm text-[#52525B]">Manage incoming and outgoing skill exchange requests.</p>
        </div>
        <div className="flex gap-2">
          <Button variant={box === 'incoming' ? 'primary' : 'secondary'} size="sm" onClick={() => setBox('incoming')}>
            Incoming
          </Button>
          <Button variant={box === 'outgoing' ? 'primary' : 'secondary'} size="sm" onClick={() => setBox('outgoing')}>
            Outgoing
          </Button>
        </div>
      </div>

      <div className="flex flex-wrap gap-2">
        {(['', 'pending', 'accepted', 'rejected', 'cancelled'] as const).map((st) => (
          <button
            key={st || 'all'}
            onClick={() => setStatusFilter(st)}
            className={`rounded-full px-3 py-1 text-xs font-medium transition-colors ${
              statusFilter === st
                ? 'bg-[#0A0A0A] text-white'
                : 'border border-[#E5E7EB] bg-white text-[#52525B] hover:text-[#0A0A0A]'
            }`}
          >
            {st ? st.charAt(0).toUpperCase() + st.slice(1) : 'All'}
          </button>
        ))}
      </div>

      {isLoading ? (
        <div className="space-y-3">
          {[1, 2, 3].map((i) => (
            <Skeleton key={i} className="h-24 w-full rounded-xl" />
          ))}
        </div>
      ) : requests.length === 0 ? (
        <div className="rounded-xl border border-[#E5E7EB] bg-white p-10 text-center text-sm text-[#52525B]">
          No {box} requests found.
        </div>
      ) : (
        <div className="space-y-3">
          {requests.map((req) => {
            const peer = box === 'incoming' ? req.sender : req.receiver
            return (
              <div
                key={req.id}
                className="flex flex-col gap-4 rounded-xl border border-[#E5E7EB] bg-white p-5 sm:flex-row sm:items-center sm:justify-between"
              >
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <Link to={`/students/${peer.id}`} className="font-semibold text-[#0A0A0A] hover:underline">
                      {peer.full_name}
                    </Link>
                    <StatusBadge status={req.status} />
                  </div>
                  <p className="text-sm text-[#52525B]">{req.message || 'No message provided.'}</p>
                  <p className="text-xs text-[#52525B]">
                    Sent {new Date(req.created_at).toLocaleDateString()}
                  </p>
                </div>

                {req.status === 'pending' && (
                  <div className="flex gap-2">
                    {box === 'incoming' ? (
                      <>
                        <Button
                          size="sm"
                          onClick={() => actionMutation.mutate({ id: req.id, action: 'accept' })}
                          disabled={actionMutation.isPending}
                        >
                          <Check className="mr-1 h-3.5 w-3.5" /> Accept
                        </Button>
                        <Button
                          variant="secondary"
                          size="sm"
                          onClick={() => actionMutation.mutate({ id: req.id, action: 'reject' })}
                          disabled={actionMutation.isPending}
                        >
                          <X className="mr-1 h-3.5 w-3.5" /> Reject
                        </Button>
                      </>
                    ) : (
                      <Button
                        variant="secondary"
                        size="sm"
                        onClick={() => actionMutation.mutate({ id: req.id, action: 'cancel' })}
                        disabled={actionMutation.isPending}
                      >
                        <Ban className="mr-1 h-3.5 w-3.5" /> Cancel
                      </Button>
                    )}
                  </div>
                )}
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
