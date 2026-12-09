import { NavLink } from 'react-router-dom'
import { navGroups } from './nav'

export default function Sidebar() {
  return (
    <aside className="fixed inset-y-0 left-0 z-30 hidden w-[72px] flex-col border-r border-border bg-white/80 backdrop-blur md:flex lg:w-60">
      <div className="flex h-16 items-center justify-center px-4 text-lg font-bold lg:justify-start">
        <span className="lg:hidden">S</span>
        <span className="hidden lg:inline">SkillSwap</span>
      </div>
      <nav className="flex-1 space-y-5 overflow-y-auto px-3 py-2">
        {navGroups.map((g) => (
          <div key={g.title}>
            <p className="mb-1 hidden px-3 text-xs font-medium uppercase tracking-wide text-muted lg:block">{g.title}</p>
            {g.items.map(({ to, label, icon: Icon }) => (
              <NavLink key={to} to={to} title={label}
                className={({ isActive }) =>
                  `flex items-center justify-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition lg:justify-start ${
                    isActive ? 'bg-brand text-white' : 'text-muted hover:bg-zinc-100'
                  }`}>
                <Icon className="h-5 w-5 shrink-0" />
                <span className="hidden lg:inline">{label}</span>
              </NavLink>
            ))}
          </div>
        ))}
      </nav>
    </aside>
  )
}
