import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { Search, Send } from 'lucide-react'
import { discoveryApi, type DiscoverStudent } from '../api/discovery.api'
import { skillsApi } from '../api/skills.api'
import { requestsApi } from '../api/requests.api'
import { Input } from '../components/ui/Input'
import { Select } from '../components/ui/Select'
import { Button } from '../components/ui/Button'
import { Modal } from '../components/ui/Modal'
import { UserAvatar } from '../components/ui/UserAvatar'
import { Skeleton } from '../components/ui/Skeleton'

export default function Explore() {
  const qc = useQueryClient()
  const [search, setSearch] = useState('')
  const [category, setCategory] = useState('')
  const [proficiency, setProficiency] = useState('')
  const [college, setCollege] = useState('')
  const [sort, setSort] = useState('')
  const [page, setPage] = useState(1)

  const [selectedStudent, setSelectedStudent] = useState<DiscoverStudent | null>(null)
  const [requestMessage, setRequestMessage] = useState('')
  const [feedback, setFeedback] = useState<string | null>(null)

  const { data: categories = [] } = useQuery({
    queryKey: ['skills', 'categories'],
    queryFn: skillsApi.categories,
  })

  const { data, isLoading } = useQuery({
    queryKey: ['discover', { search, category, proficiency, college, sort, page }],
    queryFn: () =>
      discoveryApi.list({
        search: search || undefined,
        category: category || undefined,
        proficiency: proficiency || undefined,
        college: college || undefined,
        sort: sort || undefined,
        page,
      }),
  })

  const sendRequestMutation = useMutation({
    mutationFn: () =>
      requestsApi.create({
        receiver_id: selectedStudent!.id,
        message: requestMessage || 'Hi! Would love to exchange skills with you.',
        exchange_request_skills: [],
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['requests'] })
      setSelectedStudent(null)
      setRequestMessage('')
      setFeedback('Exchange request sent!')
    },
    onError: () => {
      setFeedback('Could not send request. Please try again.')
    },
  })

  const students = data?.results ?? []
  const totalCount = data?.count ?? 0

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-[#0A0A0A]">Explore Peers</h1>
        <p className="mt-1 text-sm text-[#52525B]">
          Search students and skills, filter by category or proficiency, and send exchange requests.
        </p>
      </div>

      {feedback && (
        <div className="rounded-lg border border-[#E5E7EB] bg-white px-4 py-3 text-sm text-[#0A0A0A]">
          {feedback}
        </div>
      )}

      <div className="grid gap-3 rounded-xl border border-[#E5E7EB] bg-white p-4 sm:grid-cols-2 lg:grid-cols-5">
        <div className="relative lg:col-span-2">
          <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-[#52525B]" />
          <Input
            placeholder="Search students or skills..."
            className="pl-9"
            value={search}
            onChange={(e) => {
              setSearch(e.target.value)
              setPage(1)
            }}
          />
        </div>
        <Select
          value={category}
          onChange={(e) => {
            setCategory(e.target.value)
            setPage(1)
          }}
        >
          <option value="">All categories</option>
          {categories.map((c) => (
            <option key={c.id} value={c.slug || c.id}>
              {c.name}
            </option>
          ))}
        </Select>
        <Select
          value={proficiency}
          onChange={(e) => {
            setProficiency(e.target.value)
            setPage(1)
          }}
        >
          <option value="">Any proficiency</option>
          {[1, 2, 3, 4, 5].map((lvl) => (
            <option key={lvl} value={String(lvl)}>
              Level {lvl}+
            </option>
          ))}
        </Select>
        <Select
          value={sort}
          onChange={(e) => {
            setSort(e.target.value)
            setPage(1)
          }}
        >
          <option value="">Sort: Default</option>
          <option value="rating">Highest rated</option>
          <option value="recent">Recently active</option>
        </Select>
        <Input
          placeholder="Filter by college..."
          value={college}
          onChange={(e) => {
            setCollege(e.target.value)
            setPage(1)
          }}
          className="sm:col-span-2 lg:col-span-2"
        />
      </div>

      {isLoading ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {[1, 2, 3].map((i) => (
            <Skeleton key={i} className="h-48 w-full rounded-xl" />
          ))}
        </div>
      ) : students.length === 0 ? (
        <div className="rounded-xl border border-[#E5E7EB] bg-white p-10 text-center text-sm text-[#52525B]">
          No students matched your filters. Try broadening your search.
        </div>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {students.map((student) => (
            <div key={student.id} className="flex flex-col justify-between rounded-xl border border-[#E5E7EB] bg-white p-5">
              <div>
                <div className="flex items-center gap-3">
                  <UserAvatar name={student.full_name} src={student.avatar_url} />
                  <div>
                    <Link
                      to={`/students/${student.id}`}
                      className="font-semibold text-[#0A0A0A] hover:underline"
                    >
                      {student.full_name}
                    </Link>
                    <p className="text-xs text-[#52525B]">{student.college_name}</p>
                  </div>
                </div>
                {student.bio && <p className="mt-3 text-sm text-[#52525B] line-clamp-2">{student.bio}</p>}
                <div className="mt-3 flex flex-wrap gap-1.5">
                  {student.offered_skills?.slice(0, 3).map((s) => (
                    <span
                      key={s.id}
                      className="rounded-full bg-[#F5F5F7] px-2.5 py-0.5 text-xs font-medium text-[#0A0A0A]"
                    >
                      Teaches: {s.skill.name}
                    </span>
                  ))}
                  {student.wanted_skills?.slice(0, 2).map((s) => (
                    <span
                      key={s.id}
                      className="rounded-full border border-[#E5E7EB] px-2.5 py-0.5 text-xs text-[#52525B]"
                    >
                      Wants: {s.skill.name}
                    </span>
                  ))}
                </div>
              </div>
              <div className="mt-4 flex items-center justify-between border-t border-[#E5E7EB] pt-3">
                <Link
                  to={`/students/${student.id}`}
                  className="text-xs font-medium text-[#52525B] hover:text-[#0A0A0A]"
                >
                  View profile
                </Link>
                <Button size="sm" onClick={() => setSelectedStudent(student)}>
                  <Send className="mr-1.5 h-3.5 w-3.5" /> Request
                </Button>
              </div>
            </div>
          ))}
        </div>
      )}

      {totalCount > 0 && (
        <div className="flex items-center justify-between pt-2">
          <span className="text-xs text-[#52525B]">
            Page {page} · {totalCount} students
          </span>
          <div className="flex gap-2">
            <Button variant="secondary" size="sm" disabled={!data?.previous} onClick={() => setPage((p) => Math.max(1, p - 1))}>
              Previous
            </Button>
            <Button variant="secondary" size="sm" disabled={!data?.next} onClick={() => setPage((p) => p + 1)}>
              Next
            </Button>
          </div>
        </div>
      )}

      <Modal
        open={Boolean(selectedStudent)}
        onClose={() => setSelectedStudent(null)}
        title={`Send exchange request to ${selectedStudent?.full_name ?? ''}`}
      >
        <div className="space-y-4">
          <textarea
            rows={4}
            className="w-full rounded-lg border border-[#E5E7EB] p-3 text-sm focus:outline-none focus:ring-2 focus:ring-[#0A0A0A]"
            placeholder="Introduce yourself and mention what you'd like to teach and learn..."
            value={requestMessage}
            onChange={(e) => setRequestMessage(e.target.value)}
          />
          <div className="flex justify-end gap-2">
            <Button variant="secondary" onClick={() => setSelectedStudent(null)}>
              Cancel
            </Button>
            <Button onClick={() => sendRequestMutation.mutate()} disabled={sendRequestMutation.isPending}>
              {sendRequestMutation.isPending ? 'Sending...' : 'Send Request'}
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  )
}
