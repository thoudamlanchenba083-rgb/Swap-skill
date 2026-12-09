import { Link } from 'react-router-dom'
import { ArrowRight, BookOpen, Calendar, Sparkles, Users } from 'lucide-react'
import { useAuth } from '../context/AuthContext'

export default function Landing() {
  const { isAuthenticated } = useAuth()

  return (
    <div className="min-h-screen bg-[#F5F5F7] text-[#0A0A0A]">
      <header className="border-b border-[#E5E7EB] bg-white/80 backdrop-blur-md sticky top-0 z-20">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4 sm:px-6">
          <Link to="/" className="flex items-center gap-2 font-semibold text-lg tracking-tight">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-[#0A0A0A] text-white text-sm font-bold">
              S
            </span>
            SkillSwap
          </Link>
          <div className="flex items-center gap-3">
            {isAuthenticated ? (
              <Link
                to="/dashboard"
                className="inline-flex items-center gap-1.5 rounded-lg bg-[#0A0A0A] px-4 py-2 text-sm font-medium text-white hover:bg-neutral-800 transition-colors"
              >
                Go to Dashboard <ArrowRight className="h-4 w-4" />
              </Link>
            ) : (
              <>
                <Link
                  to="/login"
                  className="rounded-lg px-3.5 py-2 text-sm font-medium text-[#52525B] hover:text-[#0A0A0A] transition-colors"
                >
                  Log in
                </Link>
                <Link
                  to="/register"
                  className="inline-flex items-center gap-1.5 rounded-lg bg-[#0A0A0A] px-4 py-2 text-sm font-medium text-white hover:bg-neutral-800 transition-colors"
                >
                  Get started <ArrowRight className="h-4 w-4" />
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-4 py-16 sm:px-6 sm:py-24">
        <div className="mx-auto max-w-3xl text-center">
          <span className="inline-flex items-center gap-1.5 rounded-full border border-[#E5E7EB] bg-white px-3 py-1 text-xs font-medium text-[#52525B]">
            <Sparkles className="h-3.5 w-3.5 text-[#0A0A0A]" />
            Student-to-student skill exchange
          </span>
          <h1 className="mt-6 text-4xl font-semibold tracking-tight sm:text-5xl">
            Teach what you know. Learn what you need.
          </h1>
          <p className="mt-4 text-base text-[#52525B] sm:text-lg">
            Connect with peers across campus, match on complementary skills, schedule focused learning sessions, and build your reputation.
          </p>
          <div className="mt-8 flex flex-wrap items-center justify-center gap-3">
            <Link
              to={isAuthenticated ? '/dashboard' : '/register'}
              className="inline-flex items-center gap-2 rounded-lg bg-[#0A0A0A] px-5 py-2.5 text-sm font-medium text-white hover:bg-neutral-800 transition-colors"
            >
              {isAuthenticated ? 'Open Dashboard' : 'Create Student Account'}
              <ArrowRight className="h-4 w-4" />
            </Link>
            <Link
              to="/explore"
              className="inline-flex items-center gap-2 rounded-lg border border-[#E5E7EB] bg-white px-5 py-2.5 text-sm font-medium text-[#0A0A0A] hover:bg-neutral-50 transition-colors"
            >
              Explore Peers
            </Link>
          </div>
        </div>

        <div className="mt-16 grid gap-4 sm:grid-cols-3">
          <div className="rounded-xl border border-[#E5E7EB] bg-white p-6">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-[#F5F5F7]">
              <BookOpen className="h-5 w-5 text-[#0A0A0A]" />
            </div>
            <h3 className="mt-4 font-semibold">List Offered &amp; Wanted Skills</h3>
            <p className="mt-1.5 text-sm text-[#52525B]">
              Add skills you can mentor others in alongside topics you want to master, complete with proficiency levels.
            </p>
          </div>
          <div className="rounded-xl border border-[#E5E7EB] bg-white p-6">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-[#F5F5F7]">
              <Users className="h-5 w-5 text-[#0A0A0A]" />
            </div>
            <h3 className="mt-4 font-semibold">Reciprocal Peer Matching</h3>
            <p className="mt-1.5 text-sm text-[#52525B]">
              Discover students with complementary skills, availability, and campus preferences ranked by compatibility.
            </p>
          </div>
          <div className="rounded-xl border border-[#E5E7EB] bg-white p-6">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-[#F5F5F7]">
              <Calendar className="h-5 w-5 text-[#0A0A0A]" />
            </div>
            <h3 className="mt-4 font-semibold">Sessions &amp; Reviews</h3>
            <p className="mt-1.5 text-sm text-[#52525B]">
              Book online or in-person sessions, mark them complete, and leave verified peer feedback.
            </p>
          </div>
        </div>
      </main>
    </div>
  )
}
