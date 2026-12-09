import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Flag, Star } from 'lucide-react'
import { reviewsApi } from '../api/reviews.api'
import { Button } from '../components/ui/Button'
import { Input } from '../components/ui/Input'
import { Modal } from '../components/ui/Modal'
import { Skeleton } from '../components/ui/Skeleton'

export default function Reviews() {
  const qc = useQueryClient()
  const [box, setBox] = useState<'received' | 'submitted'>('received')
  const [openModal, setOpenModal] = useState(false)
  const [revieweeId, setRevieweeId] = useState('')
  const [rating, setRating] = useState(5)
  const [comment, setComment] = useState('')

  const { data: reviews = [], isLoading } = useQuery({
    queryKey: ['reviews', box],
    queryFn: () => reviewsApi.list({ box }),
    retry: false,
  })

  const createMutation = useMutation({
    mutationFn: () =>
      reviewsApi.create({
        reviewee_id: revieweeId,
        rating,
        comment,
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['reviews'] })
      setOpenModal(false)
      setRevieweeId('')
      setRating(5)
      setComment('')
    },
  })

  const reportMutation = useMutation({
    mutationFn: (id: string) => reviewsApi.report(id, 'Inappropriate content'),
  })

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-[#0A0A0A]">Reviews</h1>
          <p className="mt-1 text-sm text-[#52525B]">View feedback from completed exchanges or submit a new review.</p>
        </div>
        <div className="flex gap-2">
          <Button variant={box === 'received' ? 'primary' : 'secondary'} size="sm" onClick={() => setBox('received')}>
            Received
          </Button>
          <Button variant={box === 'submitted' ? 'primary' : 'secondary'} size="sm" onClick={() => setBox('submitted')}>
            Submitted
          </Button>
          <Button size="sm" onClick={() => setOpenModal(true)}>
            Write Review
          </Button>
        </div>
      </div>

      {isLoading ? (
        <div className="space-y-3">
          {[1, 2].map((i) => (
            <Skeleton key={i} className="h-24 w-full rounded-xl" />
          ))}
        </div>
      ) : reviews.length === 0 ? (
        <div className="rounded-xl border border-[#E5E7EB] bg-white p-10 text-center text-sm text-[#52525B]">
          No {box} reviews yet.
        </div>
      ) : (
        <div className="space-y-3">
          {reviews.map((rev) => (
            <div key={rev.id} className="rounded-xl border border-[#E5E7EB] bg-white p-5">
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-semibold text-[#0A0A0A]">
                    {box === 'received' ? rev.reviewer.full_name : rev.reviewee.full_name}
                  </p>
                  <div className="mt-1 flex items-center gap-1 text-amber-500">
                    {Array.from({ length: 5 }).map((_, i) => (
                      <Star key={i} className={`h-4 w-4 ${i < rev.rating ? 'fill-current' : 'text-neutral-300'}`} />
                    ))}
                  </div>
                </div>
                {box === 'received' && (
                  <button
                    onClick={() => reportMutation.mutate(rev.id)}
                    className="inline-flex items-center gap-1 text-xs text-[#52525B] hover:text-red-600"
                    title="Report review"
                  >
                    <Flag className="h-3.5 w-3.5" /> Report
                  </button>
                )}
              </div>
              <p className="mt-3 text-sm text-[#52525B]">{rev.comment}</p>
            </div>
          ))}
        </div>
      )}

      <Modal open={openModal} onClose={() => setOpenModal(false)} title="Submit a Review">
        <div className="space-y-4">
          <Input placeholder="Peer Student ID" value={revieweeId} onChange={(e) => setRevieweeId(e.target.value)} />
          <div className="flex items-center gap-2">
            <span className="text-sm text-[#52525B]">Rating:</span>
            {[1, 2, 3, 4, 5].map((n) => (
              <button key={n} type="button" onClick={() => setRating(n)} className="p-1">
                <Star className={`h-5 w-5 ${n <= rating ? 'fill-amber-400 text-amber-400' : 'text-neutral-300'}`} />
              </button>
            ))}
          </div>
          <textarea
            rows={4}
            className="w-full rounded-lg border border-[#E5E7EB] p-3 text-sm focus:outline-none focus:ring-2 focus:ring-[#0A0A0A]"
            placeholder="Share your experience..."
            value={comment}
            onChange={(e) => setComment(e.target.value)}
          />
          <div className="flex justify-end gap-2">
            <Button variant="secondary" onClick={() => setOpenModal(false)}>
              Cancel
            </Button>
            <Button onClick={() => createMutation.mutate()} disabled={!revieweeId || createMutation.isPending}>
              {createMutation.isPending ? 'Submitting...' : 'Submit Review'}
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  )
}
