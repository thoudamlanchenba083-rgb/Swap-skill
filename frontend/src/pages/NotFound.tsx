import { Link } from 'react-router-dom'

export default function NotFound() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-[#F5F5F7] px-4 text-center">
      <h1 className="text-4xl font-semibold text-[#0A0A0A]">404</h1>
      <p className="mt-2 text-sm text-[#52525B]">The page you are looking for does not exist.</p>
      <Link
        to="/"
        className="mt-6 rounded-lg bg-[#0A0A0A] px-4 py-2 text-sm font-medium text-white hover:bg-neutral-800"
      >
        Back to Home
      </Link>
    </div>
  )
}
