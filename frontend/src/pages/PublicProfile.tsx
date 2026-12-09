import { Link, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { ArrowLeft, GraduationCap, Star } from 'lucide-react'
import { isAxiosError } from 'axios'
import { profileApi } from '../api/profile.api'
import UserAvatar from '../components/ui/UserAvatar'
import Skeleton from '../components/ui/Skeleton'
import EmptyState from '../components/common/EmptyState'
import { mediaUrl } from '../utils/media'

export default function PublicProfile() {
  const { id = '' } = useParams()
  const q = useQuery({
    queryKey: ['public-profile', id],
    queryFn: () => profileApi.publicById(id),
    retry: (count, e) => !(isAxiosError(e) && e.response?.status === 404) && count < 1,
  })

  const back = (
    <Link to="/explore" className="inline-flex items-center gap-1 text-sm text-muted hover:text-brand">
      <ArrowLeft className="h-4 w-4" /> Back
    </Link>
  )

  if (q.isLoading) return <div className="mx-auto max-w-2xl space-y-4 p-4 md:p-8"><Skeleton className="h-40" /></div>
  if (q.isError || !q.data) {
    const notFound = isAxiosError(q.error) && q.error.response?.status === 404
    return (
      <div className="mx-auto max-w-2xl space-y-4 p-4 md:p-8">
        {back}
        <EmptyState title={notFound ? 'Profile not found' : 'Could not load profile'} description={notFound ? 'This student may not exist or is not visible.' : 'Try again in a moment.'} />
      </div>
    )
  }

  const p = q.data
  const rating = Number(p.avg_rating ?? 0)
  return (
    <div className="mx-auto max-w-2xl space-y-4 p-4 md:p-8">
      {back}
      <section className="space-y-4 rounded-2xl border border-border bg-white p-6">
        <div className="flex items-center gap-4">
          <UserAvatar name={p.full_name} src={mediaUrl(p.avatar_url)} size={72} />
          <div>
            <h1 className="text-xl font-semibold">{p.full_name}</h1>
            <p className="text-sm text-muted">{p.college_name || 'College not listed'}</p>
          </div>
        </div>
        <div className="flex flex-wrap gap-x-5 gap-y-1 text-sm text-muted">
          {(p.department || p.graduation_year) && (
            <span className="inline-flex items-center gap-1"><GraduationCap className="h-4 w-4" />{[p.department, p.graduation_year].filter(Boolean).join(' · ')}</span>
          )}
          <span className="inline-flex items-center gap-1"><Star className="h-4 w-4" />{p.review_count > 0 ? `${rating.toFixed(1)} (${p.review_count})` : 'No reviews yet'}</span>
        </div>
        {p.bio ? <p className="whitespace-pre-line text-sm">{p.bio}</p> : <p className="text-sm text-muted">This student has not added a bio.</p>}
      </section>
    </div>
  )
}
