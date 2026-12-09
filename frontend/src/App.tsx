import { Route, Routes } from 'react-router-dom'
import ProtectedRoute from './routes/ProtectedRoute'
import AppLayout from './layouts/AppLayout'
import Placeholder from './pages/Placeholder'
import DesignPreview from './pages/DesignPreview'
import Login from './pages/Login'
import Register from './pages/Register'
import VerifyEmail from './pages/VerifyEmail'
import Onboarding from './pages/Onboarding'
import MySkills from './pages/MySkills'
import Profile from './pages/Profile'
import PublicProfile from './pages/PublicProfile'

const P = (title: string) => <Placeholder title={title} />

export default function App() {
  return (
    <Routes>
      <Route path="/" element={P('Landing')} />
      <Route path="/register" element={<Register />} />
      <Route path="/login" element={<Login />} />
      <Route path="/verify-email" element={<VerifyEmail />} />
      <Route element={<ProtectedRoute />}>
        <Route path="/onboarding" element={<Onboarding />} />
        <Route element={<AppLayout />}>
          <Route path="/dashboard" element={P('Dashboard')} />
          <Route path="/explore" element={P('Explore')} />
          <Route path="/skills" element={<MySkills />} />
          <Route path="/matches" element={P('Matches')} />
          <Route path="/requests" element={P('Requests')} />
          <Route path="/sessions" element={P('Sessions')} />
          <Route path="/reviews" element={P('Reviews')} />
          <Route path="/profile" element={<Profile />} />
          <Route path="/students/:id" element={<PublicProfile />} />
          <Route path="/settings" element={P('Settings')} />
        </Route>
      </Route>
      {/* Temporary public preview of shell + design system (remove later) */}
      <Route element={<AppLayout />}>
        <Route path="/design-preview" element={<DesignPreview />} />
      </Route>
      <Route path="*" element={P('Not found')} />
    </Routes>
  )
}
