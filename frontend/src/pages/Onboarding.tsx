import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import { useQuery } from '@tanstack/react-query'
import Input from '../components/ui/Input'
import Button from '../components/ui/Button'
import SkillStep from '../components/forms/SkillStep'
import { useAuth } from '../context/AuthContext'
import { profileApi } from '../api/profile.api'
import { skillsApi } from '../api/skills.api'
import { parseApiError } from '../utils/errors'

const schema = z.object({
  full_name: z.string().trim().min(1, 'Full name is required'),
  department: z.string().max(150),
  graduation_year: z.string().regex(/^(\d{4})?$/, 'Enter a 4-digit year'),
  bio: z.string().max(1000, 'Max 1000 characters'),
  timezone: z.string().min(1, 'Timezone is required'),
})
type Values = z.infer<typeof schema>

const STEPS = ['Profile', 'Skills to teach', 'Skills to learn']

export default function Onboarding() {
  const { profile, refreshProfile, logout } = useAuth()
  const navigate = useNavigate()
  const [step, setStep] = useState(0)
  const [formError, setFormError] = useState('')
  const [finishing, setFinishing] = useState(false)

  const browserTz = Intl.DateTimeFormat().resolvedOptions().timeZone || 'UTC'
  const { register, handleSubmit, setError, formState: { errors, isSubmitting } } = useForm<Values>({
    resolver: zodResolver(schema),
    defaultValues: {
      full_name: profile?.full_name ?? '',
      department: profile?.department ?? '',
      graduation_year: profile?.graduation_year ? String(profile.graduation_year) : '',
      bio: profile?.bio ?? '',
      timezone: profile?.timezone && profile.timezone !== 'UTC' ? profile.timezone : browserTz,
    },
  })

  const offered = useQuery({ queryKey: ['my-skills', 'offered'], queryFn: () => skillsApi.mine('offered') })
  const wanted = useQuery({ queryKey: ['my-skills', 'wanted'], queryFn: () => skillsApi.mine('wanted') })

  const saveProfile = async (v: Values) => {
    setFormError('')
    try {
      await profileApi.update({
        full_name: v.full_name, department: v.department, bio: v.bio, timezone: v.timezone,
        graduation_year: v.graduation_year ? Number(v.graduation_year) : null,
      })
      setStep(1)
    } catch (e) {
      const { message, fields } = parseApiError(e)
      for (const k of ['full_name', 'department', 'graduation_year', 'bio', 'timezone'] as const) {
        if (fields[k]) setError(k, { message: fields[k] })
      }
      setFormError(message)
    }
  }

  const finish = async () => {
    setFinishing(true); setFormError('')
    try {
      await profileApi.update({ onboarding_completed: true })
      await refreshProfile()
      navigate('/dashboard', { replace: true })
    } catch (e) {
      setFormError(parseApiError(e).message || 'Could not finish onboarding.')
    } finally { setFinishing(false) }
  }

  return (
    <div className="mx-auto min-h-screen max-w-xl px-4 py-8">
      <div className="mb-6 flex items-center justify-between">
        <p className="text-xl font-bold">SkillSwap</p>
        <button onClick={async () => { await logout(); navigate('/login') }} className="text-sm text-muted underline">Log out</button>
      </div>

      <ol className="mb-6 flex gap-2">
        {STEPS.map((s, i) => (
          <li key={s} className={`flex-1 rounded-full px-3 py-1.5 text-center text-xs font-medium ${i === step ? 'bg-brand text-white' : i < step ? 'bg-green-100 text-green-800' : 'bg-zinc-200 text-muted'}`}>
            {i + 1}. {s}
          </li>
        ))}
      </ol>

      <div className="rounded-2xl border border-border bg-white p-6">
        {formError && <p className="mb-4 rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">{formError}</p>}

        {step === 0 && (
          <form onSubmit={handleSubmit(saveProfile)} className="space-y-4" noValidate>
            <h1 className="text-lg font-semibold">Tell us about you</h1>
            <Input label="Full name" error={errors.full_name?.message} {...register('full_name')} />
            <p className="text-sm text-muted">College: <span className="font-medium text-brand">{profile?.college_name || '—'}</span></p>
            <Input label="Department" error={errors.department?.message} {...register('department')} />
            <Input label="Graduation year" inputMode="numeric" placeholder="2028" error={errors.graduation_year?.message} {...register('graduation_year')} />
            <div className="space-y-1">
              <label htmlFor="bio" className="block text-sm font-medium">Short bio</label>
              <textarea id="bio" rows={3} className="w-full rounded-lg border border-border bg-white px-3 py-2.5 text-sm outline-none focus:ring-2 focus:ring-brand/20" {...register('bio')} />
              {errors.bio && <p className="text-xs text-red-600">{errors.bio.message}</p>}
            </div>
            <Input label="Timezone" error={errors.timezone?.message} {...register('timezone')} />
            <Button type="submit" loading={isSubmitting} className="w-full">Continue</Button>
          </form>
        )}

        {step === 1 && (
          <div className="space-y-5">
            <h1 className="text-lg font-semibold">What can you teach?</h1>
            <SkillStep type="offered" />
            <div className="flex gap-2">
              <Button variant="secondary" onClick={() => setStep(0)}>Back</Button>
              <Button className="flex-1" disabled={!offered.data?.length} onClick={() => setStep(2)}>Continue</Button>
            </div>
          </div>
        )}

        {step === 2 && (
          <div className="space-y-5">
            <h1 className="text-lg font-semibold">What do you want to learn?</h1>
            <SkillStep type="wanted" />
            <div className="flex gap-2">
              <Button variant="secondary" onClick={() => setStep(1)}>Back</Button>
              <Button className="flex-1" loading={finishing} disabled={!wanted.data?.length} onClick={finish}>Finish</Button>
            </div>
            <p className="text-xs text-muted">Weekly availability will be added once the backend exposes an availability endpoint.</p>
          </div>
        )}
      </div>
    </div>
  )
}
