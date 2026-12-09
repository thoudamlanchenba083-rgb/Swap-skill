import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import { authApi, type AuthUser } from '../api/auth.api'
import { profileApi, type Profile } from '../api/profile.api'
import { tokens } from '../api/axios'

interface AuthState {
  user: AuthUser | null
  profile: Profile | null
  loading: boolean
  isAuthenticated: boolean
  login: (email: string, password: string) => Promise<void>
  logout: () => Promise<void>
  refreshProfile: () => Promise<void>
}

const Ctx = createContext<AuthState>(null!)
export const useAuth = () => useContext(Ctx)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null)
  const [profile, setProfile] = useState<Profile | null>(null)
  const [loading, setLoading] = useState(!!tokens.access)

  const refreshProfile = async () => {
    const p = await profileApi.me()
    setProfile(p)
    setUser({ id: p.id, email: p.email, role: p.role, is_verified: p.is_verified })
  }

  useEffect(() => {
    if (!tokens.access) return
    refreshProfile().catch(() => tokens.clear()).finally(() => setLoading(false))
  }, [])

  const login = async (email: string, password: string) => {
    const res = await authApi.login(email, password)
    tokens.set(res.access, res.refresh)
    setUser(res.user)
    await refreshProfile()
  }

  const logout = async () => {
    try { if (tokens.refresh) await authApi.logout(tokens.refresh) } catch { /* ignore */ }
    tokens.clear(); setUser(null); setProfile(null)
  }

  return <Ctx.Provider value={{ user, profile, loading, isAuthenticated: !!user, login, logout, refreshProfile }}>{children}</Ctx.Provider>
}
