export function UserAvatar({ name, src, size = 40 }: { name: string; src?: string | null; size?: number }) {
  const initials = name.split(' ').filter(Boolean).slice(0, 2).map((w) => w[0]?.toUpperCase()).join('') || '?'
  const style = { width: size, height: size, fontSize: size / 2.6 }
  return src ? (
    <img src={src} alt={name} style={style} className="rounded-full object-cover" />
  ) : (
    <div style={style} className="flex items-center justify-center rounded-full bg-brand font-medium text-white">{initials}</div>
  )
}

export default UserAvatar
