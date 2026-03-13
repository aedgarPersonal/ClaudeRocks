/**
 * App Component — Route Definitions and Auth Guard
 *
 * DECISION: We use react-router-dom v7's data router features with
 * standard <Routes> and <Route> components. Layout routes (using <Outlet>)
 * keep the Navbar mounted across authenticated pages.
 *
 * DECISION: Auth initialization happens in a useEffect on mount. We call
 * authStore.initialize() which checks GET /api/auth/me. While this is
 * in progress, we show a full-page LoadingSpinner to avoid a flash of
 * the login page before the session check completes.
 *
 * DECISION: The ProtectedRoute wrapper redirects unauthenticated users
 * to /login. This is the standard "auth guard" pattern for SPAs.
 *
 * DECISION: "/" redirects to "/dashboard" so there's always a meaningful
 * landing page for authenticated users.
 */
import { useEffect } from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import useAuthStore from './stores/authStore'
import LoadingSpinner from './components/ui/LoadingSpinner'
import AppLayout from './components/layout/AppLayout'

// Pages — lazy loading could be added later for code splitting
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import DashboardPage from './pages/DashboardPage'
import MyRocksPage from './pages/MyRocksPage'
import ExplorePage from './pages/ExplorePage'
import NotificationsPage from './pages/NotificationsPage'
import NotFoundPage from './pages/NotFoundPage'

/**
 * Auth Guard — wraps protected routes.
 * If the user is not authenticated, redirect to /login.
 * Otherwise, render the child route normally.
 */
function ProtectedRoute({ children }) {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated)

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }

  return children
}

/**
 * Public Route Guard — wraps login/register.
 * If the user IS already authenticated, redirect to /dashboard
 * to avoid showing the login page to an already-logged-in user.
 */
function PublicRoute({ children }) {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated)

  if (isAuthenticated) {
    return <Navigate to="/dashboard" replace />
  }

  return children
}

export default function App() {
  const { isLoading, initialize } = useAuthStore()

  /**
   * On app mount, check if the user has an active session.
   * This runs once — the empty dependency array ensures that.
   */
  useEffect(() => {
    initialize()
  }, [initialize])

  // Show a spinner while we check for an existing session
  if (isLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 dark:bg-slate-900">
        <LoadingSpinner text="Loading ClaudeRocks..." />
      </div>
    )
  }

  return (
    <Routes>
      {/* Public routes — accessible without auth */}
      <Route
        path="/login"
        element={
          <PublicRoute>
            <LoginPage />
          </PublicRoute>
        }
      />
      <Route
        path="/register"
        element={
          <PublicRoute>
            <RegisterPage />
          </PublicRoute>
        }
      />

      {/* Protected routes — require authentication */}
      <Route
        element={
          <ProtectedRoute>
            <AppLayout />
          </ProtectedRoute>
        }
      >
        {/* Redirect root to dashboard */}
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/my-rocks" element={<MyRocksPage />} />
        <Route path="/explore" element={<ExplorePage />} />
        <Route path="/notifications" element={<NotificationsPage />} />
      </Route>

      {/* Catch-all 404 */}
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  )
}
