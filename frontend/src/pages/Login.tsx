import { useState } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import AuthLayout from '../layouts/AuthLayout'
import Input from '../components/ui/Input'
import Button from '../components/ui/Button'
import { useAuth } from '../context/AuthContext'
import { parseApiError } from '../utils/errors'

const schema = z.object({
  email: z.string().min(1, 'Email is required').email('Enter a valid email'),
  password: z.string().min(1, 'Password is required'),
})
type Values = z.infer<typeof schema>

export default function Login() {
  const { user, loading, login } = useAuth()
  const navigate = useNavigate()
  const [formError, setFormError] = useState('')
  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm<Values>({ resolver: zodResolver(schema) })

  if (!loading && user) return <Navigate to="/dashboard" replace />

  const onSubmit = async (v: Values) => {
    setFormError('')
    try {
      await login(v.email, v.password)
      navigate('/dashboard', { replace: true })
    } catch (e) {
      const { message } = parseApiError(e)
      setFormError(message || 'Invalid email or password.')
    }
  }

  return (
    <AuthLayout title="Welcome back" subtitle="Log in to continue swapping skills.">
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
        {formError && <p className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">{formError}</p>}
        <Input label="College email" type="email" autoComplete="email" error={errors.email?.message} {...register('email')} />
        <Input label="Password" type="password" autoComplete="current-password" error={errors.password?.message} {...register('password')} />
        <Button type="submit" loading={isSubmitting} className="w-full">Log in</Button>
      </form>
      <p className="mt-4 text-center text-sm text-muted">
        New here? <Link to="/register" className="font-medium text-brand underline">Create an account</Link>
      </p>
    </AuthLayout>
  )
}
