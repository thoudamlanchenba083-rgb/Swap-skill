import { LogOut } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import UserAvatar from '../components/ui/UserAvatar'
import { mediaUrl } from '../utils/media'

export default function Topbar() {
  const { profile, user, logout } = useAuth()
  const navigate = useNavigate()
  // Fall back to the email's local part so the avatar never shows a stray character.
  const emailName = (profile?.email ?? user?.email ?? '').split('@')[0]
  const name = profile?.full_name || emailName
  const first = profile?.full_name?.split(' ')[0]

  return (
    <header className="sticky top-0 z-20 flex h-16 items-center justify-between border-b border-border bg-white/80 px-4 backdrop-blur md:px-8">
      <span className="font-bold md:hidden">SkillSwap</span>
      <span className="hidden text-sm text-muted md:block">Welcome back{first ? `, ${first}` : ''}</span>
      <div className="flex items-center gap-3">
        <UserAvatar name={name} src={mediaUrl(profile?.avatar_url)} size={36} />
        <button
          onClick={async () => { await logout(); navigate('/login') }}
          className="rounded-lg p-2 text-muted hover:bg-zinc-100" aria-label="Log out" title="Log out">
          <LogOut className="h-5 w-5" />
        </button>
      </div>
    </header>
  )
}
