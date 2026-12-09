import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { ArrowRight, BookOpen, Calendar, Inbox, Sparkles, Star } from 'lucide-react'
import { profileApi } from '../api/profile.api'
import { skillsApi } from '../api/skills.api'
import { matchesApi } from '../api/matches.api'
import { requestsApi } from '../api/requests.api'
import { sessionsApi } from '../api/sessions.api'
import { Skeleton } from '../components/ui/Skeleton'
import { UserAvatar } from '../components/ui/UserAvatar'
import { StatusBadge } from '../components/ui/StatusBadge'

export default function Dashboard() {
  const { data: profile, isLoading: loadingProfile } = useQuery({
    queryKey: ['profile', 'me'],
    queryFn: profileApi.me,
  })
  const { data: skills = [] } = useQuery({
    queryKey: ['skills', 'mine'],
    queryFn: () => skillsApi.mine(),
  })
  const { data: matches = [], isLoading: loadingMatches } = useQuery({
    queryKey: ['matches'],
    queryFn: matchesApi.list,
    retry: false,
  })
  const { data: requests = [] } = useQuery({
    queryKey: ['requests'],
    queryFn: () => requestsApi.list(),
    retry: false,
  })
  const { data: sessions = [] } = useQuery({
    queryKey: ['sessions'],
    queryFn: () => sessionsApi.list(),
    retry: false,
  })

  const offeredCount = skills.filter((s) => s.skill_type === 'offered').length
  const wantedCount = skills.filter((s) => s.skill_type === 'wanted').length
  const pendingRequests = requests.filter((r) => r.status === 'pending').length
  const activeExchanges = sessions.filter((s) => s.status === 'scheduled' || s.status === 'confirmed').length
  const completedExchanges = sessions.filter((s) => s.status === 'completed').length

  const stats = [
    { label: 'Skills Offered / Wanted', value: `${offeredCount} / ${wantedCount}`, icon: BookOpen, to: '/skills' },
    { label: 'Active / Completed', value: `${activeExchanges} / ${completedExchanges}`, icon: Calendar, to: '/sessions' },
    { label: 'Pending Requests', value: String(pendingRequests), icon: Inbox, to: '/requests' },
    {
      label: 'Average Rating',
      value: profile?.avg_rating ? `${Number(profile.avg_rating).toFixed(1)} ★` : 'No ratings',
      icon: Star,
      to: '/reviews',
    },
  ]

  return (
    <div className="space-y-6">
      <div className="rounded-xl border border-[#E5E7EB] bg-white p-6">
        {loadingProfile ? (
          <Skeleton className="h-8 w-64" />
        ) : (
          <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <h1 className="text-2xl font-semibold tracking-tight text-[#0A0A0A]">
                Welcome back, {profile?.full_name || 'Student'}
              </h1>
              <p className="mt-1 text-sm text-[#52525B]">
                {profile?.college_name || 'Complete your profile'} · Manage your skills, matches, and upcoming sessions.
              </p>
            </div>
            <div className="flex gap-2">
              <Link
                to="/explore"
                className="inline-flex items-center gap-1.5 rounded-lg bg-[#0A0A0A] px-4 py-2 text-sm font-medium text-white hover:bg-neutral-800"
              >
                Explore Peers <ArrowRight className="h-4 w-4" />
              </Link>
            </div>
          </div>
        )}
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {stats.map((s) => {
          const Icon = s.icon
          return (
            <Link
              key={s.label}
              to={s.to}
              className="rounded-xl border border-[#E5E7EB] bg-white p-5 hover:border-neutral-300 transition-colors"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-medium text-[#52525B]">{s.label}</span>
                <Icon className="h-4 w-4 text-[#52525B]" />
              </div>
              <div className="mt-3 text-2xl font-semibold text-[#0A0A0A]">{s.value}</div>
            </Link>
          )
        })}
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <section className="rounded-xl border border-[#E5E7EB] bg-white p-6">
          <div className="flex items-center justify-between">
            <h2 className="flex items-center gap-2 text-base font-semibold text-[#0A0A0A]">
              <Sparkles className="h-4 w-4" /> Recommended Matches
            </h2>
            <Link to="/matches" className="text-xs font-medium text-[#52525B] hover:text-[#0A0A0A]">
              View all
            </Link>
          </div>
          <div className="mt-4 space-y-3">
            {loadingMatches ? (
              <Skeleton className="h-16 w-full" />
            ) : matches.length === 0 ? (
              <p className="text-sm text-[#52525B]">
                No matches yet. Add more offered and wanted skills to see reciprocal peers.
              </p>
            ) : (
              matches.slice(0, 4).map((m, idx) => (
                <div
                  key={m.student.id || idx}
                  className="flex items-center justify-between rounded-lg border border-[#E5E7EB] p-3"
                >
                  <div className="flex items-center gap-3">
                    <UserAvatar name={m.student.full_name} src={m.student.avatar_url} />
                    <div>
                      <Link
                        to={`/students/${m.student.id}`}
                        className="text-sm font-medium text-[#0A0A0A] hover:underline"
                      >
                        {m.student.full_name}
                      </Link>
                      <p className="text-xs text-[#52525B]">{m.student.college_name}</p>
                    </div>
                  </div>
                  <div className="text-right">
                    <span className="inline-block rounded-full bg-[#F5F5F7] px-2.5 py-0.5 text-xs font-semibold text-[#0A0A0A]">
                      {Math.round(m.compatibility_score)}% match
                    </span>
                  </div>
                </div>
              ))
            )}
          </div>
        </section>

        <section className="rounded-xl border border-[#E5E7EB] bg-white p-6">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-semibold text-[#0A0A0A]">Recent Activity</h2>
            <Link to="/requests" className="text-xs font-medium text-[#52525B] hover:text-[#0A0A0A]">
              View requests
            </Link>
          </div>
          <div className="mt-4 space-y-3">
            {requests.length === 0 ? (
              <p className="text-sm text-[#52525B]">No recent exchange requests yet.</p>
            ) : (
              requests.slice(0, 4).map((req) => (
                <div
                  key={req.id}
                  className="flex items-center justify-between rounded-lg border border-[#E5E7EB] p-3"
                >
                  <div>
                    <p className="text-sm font-medium text-[#0A0A0A]">
                      {req.sender.full_name} → {req.receiver.full_name}
                    </p>
                    <p className="text-xs text-[#52525B] line-clamp-1">{req.message || 'Skill exchange request'}</p>
                  </div>
                  <StatusBadge status={req.status} />
                </div>
              ))
            )}
          </div>
        </section>
      </div>
    </div>
  )
}
