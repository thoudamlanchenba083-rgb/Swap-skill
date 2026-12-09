import { Route, Routes } from 'react-router-dom'
import ProtectedRoute from './routes/ProtectedRoute'
import AppLayout from './layouts/AppLayout'
import Landing from './pages/Landing'
import DesignPreview from './pages/DesignPreview'
import Login from './pages/Login'
import Register from './pages/Register'
import VerifyEmail from './pages/VerifyEmail'
import Onboarding from './pages/Onboarding'
import Dashboard from './pages/Dashboard'
import Explore from './pages/Explore'
import MySkills from './pages/MySkills'
import Matches from './pages/Matches'
import Requests from './pages/Requests'
import Sessions from './pages/Sessions'
import Reviews from './pages/Reviews'
import Profile from './pages/Profile'
import PublicProfile from './pages/PublicProfile'
import Settings from './pages/Settings'
import NotFound from './pages/NotFound'

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/register" element={<Register />} />
      <Route path="/login" element={<Login />} />
      <Route path="/verify-email" element={<VerifyEmail />} />
      <Route element={<ProtectedRoute />}>
        <Route path="/onboarding" element={<Onboarding />} />
        <Route element={<AppLayout />}>
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/explore" element={<Explore />} />
          <Route path="/skills" element={<MySkills />} />
          <Route path="/matches" element={<Matches />} />
          <Route path="/requests" element={<Requests />} />
          <Route path="/sessions" element={<Sessions />} />
          <Route path="/reviews" element={<Reviews />} />
          <Route path="/profile" element={<Profile />} />
          <Route path="/students/:id" element={<PublicProfile />} />
          <Route path="/settings" element={<Settings />} />
        </Route>
      </Route>
      <Route element={<AppLayout />}>
        <Route path="/design-preview" element={<DesignPreview />} />
      </Route>
      <Route path="*" element={<NotFound />} />
    </Routes>
  )
}
