import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function ProtectedRoute() {
  const { user, profile, loading } = useAuth()
  const { pathname } = useLocation()

  if (loading) return <div className="p-8 text-muted">Loading…</div>
  if (!user) return <Navigate to="/login" replace />
  // Incomplete profile -> onboarding
  if (profile && !profile.onboarding_completed && pathname !== '/onboarding')
    return <Navigate to="/onboarding" replace />
  return <Outlet />
}
