/**
 * Top Navigation Bar
 *
 * DECISION: The navbar uses a responsive design pattern:
 * - Desktop: horizontal nav links, user info, and action buttons
 * - Mobile: hamburger menu that toggles a vertical dropdown
 *
 * DECISION: We use NavLink from react-router-dom instead of Link because
 * NavLink provides an isActive prop that lets us highlight the current page.
 *
 * DECISION: The notification badge (unread count) is rendered inline in
 * the nav link. It comes from the notification store, which is polled
 * every 30s by the useNotificationPolling hook in AppLayout.
 *
 * DECISION: All icons come from lucide-react for visual consistency.
 * Lucide icons are tree-shakable, so unused icons are excluded from the bundle.
 */
import { useState } from 'react'
import { NavLink, useNavigate } from 'react-router-dom'
import {
  Mountain,
  LayoutDashboard,
  Target,
  Compass,
  Bell,
  Sun,
  Moon,
  LogOut,
  Menu,
  X,
} from 'lucide-react'
import clsx from 'clsx'
import useAuthStore from '../../stores/authStore'
import useThemeStore from '../../stores/themeStore'
import useNotificationStore from '../../stores/notificationStore'
import NotificationBadge from '../notifications/NotificationBadge'

/**
 * Navigation link data — keeps the JSX clean.
 * Each entry maps a label to an icon and route path.
 */
const navLinks = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/my-rocks', label: 'My Rocks', icon: Target },
  { to: '/explore', label: 'Explore', icon: Compass },
]

export default function Navbar() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)
  const { user, logout } = useAuthStore()
  const { theme, toggleTheme } = useThemeStore()
  const unreadCount = useNotificationStore((s) => s.unreadCount)
  const navigate = useNavigate()

  const handleLogout = async () => {
    await logout()
    navigate('/login')
  }

  return (
    <nav className="sticky top-0 z-40 border-b border-slate-200 bg-white/80 backdrop-blur-lg dark:border-slate-700 dark:bg-slate-900/80">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="flex h-16 items-center justify-between">
          {/* Logo / Brand */}
          <NavLink
            to="/dashboard"
            className="flex items-center gap-2 text-lg font-bold text-primary dark:text-primary-light"
          >
            <Mountain size={24} />
            <span className="hidden sm:inline">ClaudeRocks</span>
          </NavLink>

          {/* Desktop Navigation Links */}
          <div className="hidden md:flex md:items-center md:gap-1">
            {navLinks.map(({ to, label, icon: Icon }) => (
              <NavLink
                key={to}
                to={to}
                className={({ isActive }) =>
                  clsx(
                    'flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium transition-colors',
                    isActive
                      ? 'bg-primary/10 text-primary dark:text-primary-light'
                      : 'text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800'
                  )
                }
              >
                <Icon size={18} />
                {label}
              </NavLink>
            ))}

            {/* Notifications link with badge */}
            <NavLink
              to="/notifications"
              className={({ isActive }) =>
                clsx(
                  'relative flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium transition-colors',
                  isActive
                    ? 'bg-primary/10 text-primary dark:text-primary-light'
                    : 'text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800'
                )
              }
            >
              <Bell size={18} />
              Notifications
              <NotificationBadge count={unreadCount} />
            </NavLink>
          </div>

          {/* Right side: user info + actions */}
          <div className="hidden md:flex md:items-center md:gap-3">
            {/* Dark mode toggle */}
            <button
              onClick={toggleTheme}
              className="rounded-lg p-2 text-slate-500 hover:bg-slate-100 dark:text-slate-400 dark:hover:bg-slate-800 transition-colors"
              aria-label={`Switch to ${theme === 'light' ? 'dark' : 'light'} mode`}
            >
              {theme === 'light' ? <Moon size={18} /> : <Sun size={18} />}
            </button>

            {/* User name display */}
            <span className="text-sm font-medium text-slate-700 dark:text-slate-300">
              {user?.full_name}
            </span>

            {/* Logout button */}
            <button
              onClick={handleLogout}
              className="flex items-center gap-1.5 rounded-lg px-3 py-2 text-sm text-slate-500 hover:bg-red-50 hover:text-red-600 dark:text-slate-400 dark:hover:bg-red-900/20 dark:hover:text-red-400 transition-colors"
            >
              <LogOut size={16} />
              Logout
            </button>
          </div>

          {/* Mobile hamburger button */}
          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="rounded-lg p-2 text-slate-500 hover:bg-slate-100 md:hidden dark:text-slate-400 dark:hover:bg-slate-800"
            aria-label="Toggle navigation menu"
          >
            {mobileMenuOpen ? <X size={22} /> : <Menu size={22} />}
          </button>
        </div>
      </div>

      {/* Mobile Navigation Menu (dropdown) */}
      {mobileMenuOpen && (
        <div className="border-t border-slate-200 bg-white px-4 pb-4 pt-2 md:hidden dark:border-slate-700 dark:bg-slate-900 animate-slide-in">
          {/* User info in mobile menu */}
          <div className="mb-3 border-b border-slate-100 pb-3 dark:border-slate-700">
            <p className="text-sm font-medium text-slate-700 dark:text-slate-300">
              {user?.full_name}
            </p>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              {user?.email}
            </p>
          </div>

          {/* Navigation links */}
          {navLinks.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              onClick={() => setMobileMenuOpen(false)}
              className={({ isActive }) =>
                clsx(
                  'flex items-center gap-2 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors',
                  isActive
                    ? 'bg-primary/10 text-primary dark:text-primary-light'
                    : 'text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800'
                )
              }
            >
              <Icon size={18} />
              {label}
            </NavLink>
          ))}

          {/* Notifications link (mobile) */}
          <NavLink
            to="/notifications"
            onClick={() => setMobileMenuOpen(false)}
            className={({ isActive }) =>
              clsx(
                'relative flex items-center gap-2 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors',
                isActive
                  ? 'bg-primary/10 text-primary dark:text-primary-light'
                  : 'text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800'
              )
            }
          >
            <Bell size={18} />
            Notifications
            <NotificationBadge count={unreadCount} />
          </NavLink>

          {/* Bottom actions: theme toggle + logout */}
          <div className="mt-3 flex items-center gap-2 border-t border-slate-100 pt-3 dark:border-slate-700">
            <button
              onClick={toggleTheme}
              className="rounded-lg p-2 text-slate-500 hover:bg-slate-100 dark:text-slate-400 dark:hover:bg-slate-800 transition-colors"
              aria-label={`Switch to ${theme === 'light' ? 'dark' : 'light'} mode`}
            >
              {theme === 'light' ? <Moon size={18} /> : <Sun size={18} />}
            </button>

            <button
              onClick={handleLogout}
              className="flex items-center gap-1.5 rounded-lg px-3 py-2 text-sm text-red-600 hover:bg-red-50 dark:text-red-400 dark:hover:bg-red-900/20 transition-colors"
            >
              <LogOut size={16} />
              Logout
            </button>
          </div>
        </div>
      )}
    </nav>
  )
}
