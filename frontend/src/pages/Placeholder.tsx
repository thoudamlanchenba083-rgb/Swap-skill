export default function Placeholder({ title }: { title: string }) {
  return (
    <div className="mx-auto max-w-xl p-8">
      <h1 className="text-2xl font-semibold">{title}</h1>
      <p className="mt-2 text-muted">Coming in a later phase.</p>
    </div>
  )
}
