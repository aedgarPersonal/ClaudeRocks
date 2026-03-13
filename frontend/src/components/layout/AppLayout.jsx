/**
 * Application Layout Wrapper
 *
 * DECISION: This component wraps all authenticated pages. It provides:
 * 1. The navigation bar (always visible)
 * 2. The main content area (via Outlet from react-router-dom)
 * 3. Notification polling (via the useNotificationPolling hook)
 *
 * DECISION: We use react-router-dom's Outlet pattern (layout routes) so
 * that the Navbar isn't re-mounted on every page navigation. This keeps
 * the nav state (mobile menu, etc.) stable across route changes.
 *
 * DECISION: The min-h-screen with flex-col layout ensures the page always
 * fills the viewport, even when content is short.
 */
import { Outlet } from 'react-router-dom'
import Navbar from './Navbar'
import { useNotificationPolling } from '../../hooks/useNotificationPolling'

export default function AppLayout() {
  // Start polling for unread notification count (every 30s)
  useNotificationPolling()

  return (
    <div className="flex min-h-screen flex-col bg-slate-50 dark:bg-slate-900 transition-colors duration-200">
      <Navbar />
      <main className="flex-1">
        <div className="mx-auto max-w-7xl px-4 py-6 sm:px-6 lg:px-8">
          <Outlet />
        </div>
      </main>
    </div>
  )
}
