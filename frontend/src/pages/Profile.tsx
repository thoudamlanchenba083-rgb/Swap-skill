import { useRef, useState } from 'react'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import { Camera, Star } from 'lucide-react'
import Input from '../components/ui/Input'
import Select from '../components/ui/Select'
import Button from '../components/ui/Button'
import Skeleton from '../components/ui/Skeleton'
import UserAvatar from '../components/ui/UserAvatar'
import { useAuth } from '../context/AuthContext'
import { useToast } from '../context/ToastContext'
import { profileApi } from '../api/profile.api'
import { parseApiError } from '../utils/errors'
import { mediaUrl } from '../utils/media'

const schema = z.object({
  full_name: z.string().trim().min(1, 'Full name is required').max(150),
  department: z.string().max(150),
  graduation_year: z.string().regex(/^(\d{4})?$/, 'Enter a 4-digit year'),
  bio: z.string().max(1000, 'Max 1000 characters'),
  timezone: z.string().min(1, 'Timezone is required'),
  college_preference: z.enum(['any', 'same_college']),
})
type Values = z.infer<typeof schema>

export default function Profile() {
  const { profile, refreshProfile } = useAuth()
  const { toast } = useToast()
  const fileRef = useRef<HTMLInputElement>(null)
  const [uploading, setUploading] = useState(false)
  const [formError, setFormError] = useState('')

  const { register, handleSubmit, setError, reset, formState: { errors, isSubmitting, isDirty } } = useForm<Values>({
    resolver: zodResolver(schema),
    values: profile ? {
      full_name: profile.full_name,
      department: profile.department,
      graduation_year: profile.graduation_year ? String(profile.graduation_year) : '',
      bio: profile.bio,
      timezone: profile.timezone,
      college_preference: profile.college_preference === 'same_college' ? 'same_college' : 'any',
    } : undefined,
  })

  if (!profile) return <div className="mx-auto max-w-3xl space-y-4 p-4 md:p-8"><Skeleton className="h-28" /><Skeleton className="h-72" /></div>

  const onSave = async (v: Values) => {
    setFormError('')
    try {
      const updated = await profileApi.update({
        full_name: v.full_name, department: v.department, bio: v.bio, timezone: v.timezone,
        college_preference: v.college_preference,
        graduation_year: v.graduation_year ? Number(v.graduation_year) : null,
      })
      await refreshProfile()
      reset({ ...v, full_name: updated.full_name })
      toast('success', 'Profile saved')
    } catch (e) {
      const { message, fields } = parseApiError(e)
      for (const k of ['full_name', 'department', 'graduation_year', 'bio', 'timezone', 'college_preference'] as const) {
        if (fields[k]) setError(k, { message: fields[k] })
      }
      setFormError(message)
    }
  }

  const onAvatar = async (file?: File) => {
    if (!file) return
    setUploading(true)
    try {
      await profileApi.uploadAvatar(file)
      await refreshProfile()
      toast('success', 'Photo updated')
    } catch (e) {
      const { message, fields } = parseApiError(e)
      toast('error', fields.avatar || message || 'Could not upload photo')
    } finally {
      setUploading(false)
      if (fileRef.current) fileRef.current.value = ''
    }
  }

  const rating = Number(profile.avg_rating ?? 0)

  return (
    <div className="mx-auto max-w-3xl space-y-6 p-4 md:p-8">
      <h1 className="text-2xl font-semibold">Profile</h1>

      <section className="flex flex-col items-center gap-4 rounded-2xl border border-border bg-white p-6 sm:flex-row">
        <div className="relative">
          <UserAvatar name={profile.full_name || profile.email.split('@')[0]} src={mediaUrl(profile.avatar_url)} size={88} />
          <button type="button" aria-label="Change photo" disabled={uploading} onClick={() => fileRef.current?.click()}
            className="absolute -bottom-1 -right-1 rounded-full border border-border bg-white p-2 shadow hover:bg-zinc-50 disabled:opacity-50">
            <Camera className="h-4 w-4" />
          </button>
          <input ref={fileRef} type="file" accept="image/jpeg,image/png,image/webp" className="hidden" onChange={(e) => onAvatar(e.target.files?.[0])} />
        </div>
        <div className="text-center sm:text-left">
          <p className="text-lg font-semibold">{profile.full_name || 'Add your name below'}</p>
          <p className="text-sm text-muted">{profile.email}</p>
          <p className="text-sm text-muted">{profile.college_name || 'College not set'}</p>
          <p className="mt-1 inline-flex items-center gap-1 text-sm">
            <Star className="h-4 w-4" />
            {profile.review_count > 0 ? `${rating.toFixed(1)} · ${profile.review_count} review${profile.review_count === 1 ? '' : 's'}` : 'No reviews yet'}
          </p>
          <p className="mt-1 text-xs text-muted">JPEG, PNG or WebP, up to 2 MB.</p>
        </div>
      </section>

      <form onSubmit={handleSubmit(onSave)} noValidate className="space-y-4 rounded-2xl border border-border bg-white p-6">
        <h2 className="font-semibold">Your details</h2>
        {formError && <p className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">{formError}</p>}
        <Input label="Full name" error={errors.full_name?.message} {...register('full_name')} />
        <div className="grid gap-4 sm:grid-cols-2">
          <Input label="Department" error={errors.department?.message} {...register('department')} />
          <Input label="Graduation year" inputMode="numeric" placeholder="2028" error={errors.graduation_year?.message} {...register('graduation_year')} />
        </div>
        <div className="space-y-1">
          <label htmlFor="bio" className="block text-sm font-medium">Short bio</label>
          <textarea id="bio" rows={4} className="w-full rounded-lg border border-border bg-white px-3 py-2.5 text-sm outline-none focus:ring-2 focus:ring-brand/20" {...register('bio')} />
          {errors.bio && <p className="text-xs text-red-600">{errors.bio.message}</p>}
        </div>
        <div className="grid gap-4 sm:grid-cols-2">
          <Input label="Timezone" placeholder="Asia/Kolkata" error={errors.timezone?.message} {...register('timezone')} />
          <Select label="Match me with" error={errors.college_preference?.message} {...register('college_preference')}>
            <option value="any">Any college</option>
            <option value="same_college">Same college only</option>
          </Select>
        </div>
        <div className="flex justify-end">
          <Button type="submit" loading={isSubmitting} disabled={!isDirty}>Save changes</Button>
        </div>
      </form>
    </div>
  )
}
