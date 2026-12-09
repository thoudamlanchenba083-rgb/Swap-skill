import { CalendarClock, Compass, Handshake, Home, Inbox, Settings, Sparkles, Star, User, type LucideIcon } from 'lucide-react'

export type NavItem = { to: string; label: string; icon: LucideIcon }

export const navGroups: { title: string; items: NavItem[] }[] = [
  { title: 'Layout', items: [
    { to: '/dashboard', label: 'Dashboard', icon: Home },
    { to: '/explore', label: 'Explore', icon: Compass },
    { to: '/skills', label: 'My Skills', icon: Sparkles },
    { to: '/matches', label: 'Matches', icon: Handshake },
  ]},
  { title: 'Exchange', items: [
    { to: '/requests', label: 'Requests', icon: Inbox },
    { to: '/sessions', label: 'Sessions', icon: CalendarClock },
    { to: '/reviews', label: 'Reviews', icon: Star },
  ]},
  { title: 'Account', items: [
    { to: '/profile', label: 'Profile', icon: User },
    { to: '/settings', label: 'Settings', icon: Settings },
  ]},
]

export const mobileNav: NavItem[] = [
  { to: '/dashboard', label: 'Home', icon: Home },
  { to: '/explore', label: 'Explore', icon: Compass },
  { to: '/matches', label: 'Matches', icon: Handshake },
  { to: '/sessions', label: 'Sessions', icon: CalendarClock },
  { to: '/profile', label: 'Profile', icon: User },
]
