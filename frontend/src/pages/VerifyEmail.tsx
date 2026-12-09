import { useEffect, useRef, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { CheckCircle2, Loader2, XCircle } from 'lucide-react'
import AuthLayout from '../layouts/AuthLayout'
import Button from '../components/ui/Button'
import { authApi } from '../api/auth.api'
import { parseApiError } from '../utils/errors'

export default function VerifyEmail() {
  const [params] = useSearchParams()
  const token = params.get('token')
  const [state, setState] = useState<'loading' | 'ok' | 'error'>(token ? 'loading' : 'error')
  const [message, setMessage] = useState(token ? '' : 'Missing verification token.')
  const ran = useRef(false) // StrictMode runs effects twice in dev; a token is single-use

  useEffect(() => {
    if (!token || ran.current) return
    ran.current = true
    authApi.verifyEmail(token)
      .then(() => setState('ok'))
      .catch((e) => { setMessage(parseApiError(e).message || 'This link is invalid or has expired.'); setState('error') })
  }, [token])

  return (
    <AuthLayout title="Email verification">
      <div className="text-center">
        {state === 'loading' && <Loader2 className="mx-auto h-8 w-8 animate-spin text-muted" />}
        {state === 'ok' && (<><CheckCircle2 className="mx-auto mb-3 h-10 w-10 text-green-600" /><p className="text-sm">Your email is verified. You can now log in.</p></>)}
        {state === 'error' && (<><XCircle className="mx-auto mb-3 h-10 w-10 text-red-600" /><p className="text-sm">{message}</p></>)}
        {state !== 'loading' && <Link to="/login" className="mt-6 inline-block"><Button>Go to login</Button></Link>}
      </div>
    </AuthLayout>
  )
}
