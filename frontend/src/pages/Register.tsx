import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import { MailCheck } from 'lucide-react'
import AuthLayout from '../layouts/AuthLayout'
import Input from '../components/ui/Input'
import Button from '../components/ui/Button'
import { authApi } from '../api/auth.api'
import { parseApiError } from '../utils/errors'

const schema = z
  .object({
    full_name: z.string().trim().min(1, 'Full name is required').max(150),
    email: z.string().min(1, 'College email is required').email('Enter a valid email'),
    password: z.string().min(8, 'Use at least 8 characters'),
    confirm: z.string().min(1, 'Confirm your password'),
  })
  .refine((d) => d.password === d.confirm, { path: ['confirm'], message: 'Passwords do not match' })
type Values = z.infer<typeof schema>

export default function Register() {
  const [formError, setFormError] = useState('')
  const [sentTo, setSentTo] = useState<string | null>(null)
  const { register, handleSubmit, setError, formState: { errors, isSubmitting } } = useForm<Values>({ resolver: zodResolver(schema) })

  const onSubmit = async (v: Values) => {
    setFormError('')
    try {
      await authApi.register({ email: v.email, password: v.password, full_name: v.full_name })
      setSentTo(v.email.trim().toLowerCase())
    } catch (e) {
      const { message, fields } = parseApiError(e)
      for (const key of ['email', 'password', 'full_name'] as const) {
        if (fields[key]) setError(key, { message: fields[key] })
      }
      if (message) setFormError(message)
      else if (Object.keys(fields).length && !['email', 'password', 'full_name'].some((k) => fields[k])) setFormError(Object.values(fields)[0])
    }
  }

  if (sentTo) {
    return (
      <AuthLayout title="Check your email">
        <div className="text-center">
          <MailCheck className="mx-auto mb-3 h-10 w-10 text-green-600" />
          <p className="text-sm text-muted">We sent a verification link to <span className="font-medium text-brand">{sentTo}</span>. Open it to activate your account, then log in.</p>
          <Link to="/login" className="mt-6 inline-block"><Button>Go to login</Button></Link>
        </div>
      </AuthLayout>
    )
  }

  return (
    <AuthLayout title="Create your account" subtitle="Use your college email to join SkillSwap.">
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
        {formError && <p className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">{formError}</p>}
        <Input label="Full name" autoComplete="name" error={errors.full_name?.message} {...register('full_name')} />
        <Input label="College email" type="email" autoComplete="email" error={errors.email?.message} {...register('email')} />
        <Input label="Password" type="password" autoComplete="new-password" error={errors.password?.message} {...register('password')} />
        <Input label="Confirm password" type="password" autoComplete="new-password" error={errors.confirm?.message} {...register('confirm')} />
        <Button type="submit" loading={isSubmitting} className="w-full">Create account</Button>
      </form>
      <p className="mt-4 text-center text-sm text-muted">
        Already have an account? <Link to="/login" className="font-medium text-brand underline">Log in</Link>
      </p>
    </AuthLayout>
  )
}
