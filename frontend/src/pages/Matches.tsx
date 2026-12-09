import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { ArrowLeftRight, Send, Sparkles } from 'lucide-react'
import { matchesApi, type MatchItem } from '../api/matches.api'
import { requestsApi } from '../api/requests.api'
import { Button } from '../components/ui/Button'
import { Modal } from '../components/ui/Modal'
import { UserAvatar } from '../components/ui/UserAvatar'
import { Skeleton } from '../components/ui/Skeleton'

export default function Matches() {
  const qc = useQueryClient()
  const [selectedMatch, setSelectedMatch] = useState<MatchItem | null>(null)
  const [message, setMessage] = useState('')

  const { data: matches = [], isLoading } = useQuery({
    queryKey: ['matches'],
    queryFn: matchesApi.list,
  })

  const sortedMatches = [...matches].sort((a, b) => {
    if (a.is_reciprocal !== b.is_reciprocal) return a.is_reciprocal ? -1 : 1
    return b.compatibility_score - a.compatibility_score
  })

  const sendMutation = useMutation({
    mutationFn: () =>
      requestsApi.create({
        receiver_id: selectedMatch!.student.id,
        message: message || 'Hi! We are a great skill match. Want to swap?',
        exchange_request_skills: [],
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['requests'] })
      setSelectedMatch(null)
      setMessage('')
    },
  })

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-[#0A0A0A]">Recommended Matches</h1>
        <p className="mt-1 text-sm text-[#52525B]">
          Reciprocal matches appear first, ranked by backend compatibility score.
        </p>
      </div>

      {isLoading ? (
        <div className="space-y-3">
          {[1, 2, 3].map((i) => (
            <Skeleton key={i} className="h-32 w-full rounded-xl" />
          ))}
        </div>
      ) : sortedMatches.length === 0 ? (
        <div className="rounded-xl border border-[#E5E7EB] bg-white p-10 text-center text-sm text-[#52525B]">
          No matches found yet. Add skills you can teach and want to learn in{' '}
          <Link to="/skills" className="font-medium text-[#0A0A0A] underline">
            My Skills
          </Link>
          .
        </div>
      ) : (
        <div className="space-y-4">
          {sortedMatches.map((m, idx) => (
            <div key={m.student.id || idx} className="rounded-xl border border-[#E5E7EB] bg-white p-5">
              <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
                <div className="flex items-center gap-3">
                  <UserAvatar name={m.student.full_name} src={m.student.avatar_url} />
                  <div>
                    <div className="flex items-center gap-2">
                      <Link
                        to={`/students/${m.student.id}`}
                        className="font-semibold text-[#0A0A0A] hover:underline"
                      >
                        {m.student.full_name}
                      </Link>
                      {m.is_reciprocal && (
                        <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2 py-0.5 text-xs font-medium text-emerald-700">
                          <ArrowLeftRight className="h-3 w-3" /> Reciprocal
                        </span>
                      )}
                    </div>
                    <p className="text-xs text-[#52525B]">{m.student.college_name}</p>
                  </div>
                </div>
                <div className="flex items-center gap-3">
                  <span className="inline-flex items-center gap-1 rounded-full bg-[#F5F5F7] px-3 py-1 text-sm font-semibold text-[#0A0A0A]">
                    <Sparkles className="h-3.5 w-3.5" /> {Math.round(m.compatibility_score)}%
                  </span>
                  <Button size="sm" onClick={() => setSelectedMatch(m)}>
                    <Send className="mr-1.5 h-3.5 w-3.5" /> Request
                  </Button>
                </div>
              </div>

              <div className="mt-4 grid gap-3 border-t border-[#E5E7EB] pt-4 text-xs sm:grid-cols-2">
                <div>
                  <span className="font-medium text-[#52525B]">They can teach you: </span>
                  <span className="text-[#0A0A0A]">
                    {m.matching_offered_skills?.length ? m.matching_offered_skills.join(', ') : '—'}
                  </span>
                </div>
                <div>
                  <span className="font-medium text-[#52525B]">You can teach them: </span>
                  <span className="text-[#0A0A0A]">
                    {m.matching_wanted_skills?.length ? m.matching_wanted_skills.join(', ') : '—'}
                  </span>
                </div>
              </div>

              {m.breakdown && (
                <div className="mt-3 flex flex-wrap gap-3 text-xs text-[#52525B]">
                  <span>Skill: {Math.round(m.breakdown.skill_compatibility)}%</span>
                  <span>Availability: {Math.round(m.breakdown.availability)}%</span>
                  <span>Proficiency: {Math.round(m.breakdown.proficiency)}%</span>
                  <span>College: {Math.round(m.breakdown.college_compatibility)}%</span>
                  <span>Reputation: {Math.round(m.breakdown.reputation)}%</span>
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      <Modal
        open={Boolean(selectedMatch)}
        onClose={() => setSelectedMatch(null)}
        title={`Request exchange with ${selectedMatch?.student.full_name ?? ''}`}
      >
        <div className="space-y-4">
          <textarea
            rows={4}
            className="w-full rounded-lg border border-[#E5E7EB] p-3 text-sm focus:outline-none focus:ring-2 focus:ring-[#0A0A0A]"
            placeholder="Write a short message..."
            value={message}
            onChange={(e) => setMessage(e.target.value)}
          />
          <div className="flex justify-end gap-2">
            <Button variant="secondary" onClick={() => setSelectedMatch(null)}>
              Cancel
            </Button>
            <Button onClick={() => sendMutation.mutate()} disabled={sendMutation.isPending}>
              {sendMutation.isPending ? 'Sending...' : 'Send Request'}
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  )
}
