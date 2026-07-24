import { Outlet } from 'react-router-dom'

export default function MainLayout() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-slate-900 to-gray-950 flex flex-col">
      <main className="flex-1 flex items-center justify-center px-4 py-12">
        <Outlet />
      </main>
      <footer className="py-6 text-center">
        <p className="text-gray-500 text-sm">
          &copy; {new Date().getFullYear()} Sunrise AI. All rights reserved.
        </p>
      </footer>
    </div>
  )
}