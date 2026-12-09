import { Outlet } from 'react-router-dom'
import Sidebar from './Sidebar'
import Topbar from './Topbar'
import BottomNav from './BottomNav'

export default function AppLayout() {
  return (
    <div className="min-h-screen">
      <Sidebar />
      <div className="md:pl-[72px] lg:pl-60">
        <Topbar />
        <main className="p-4 pb-24 md:p-8 md:pb-8"><Outlet /></main>
      </div>
      <BottomNav />
    </div>
  )
}
