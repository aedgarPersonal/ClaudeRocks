/**
 * Login Page
 *
 * DECISION: The login page uses a centered card on a gradient background
 * to create a professional first impression. This pattern is standard
 * for enterprise SaaS applications.
 *
 * DECISION: Form validation is done inline (not on blur) to give
 * immediate feedback. We validate on submit rather than on every
 * keystroke to avoid being annoying.
 *
 * DECISION: After successful login, we navigate to /dashboard using
 * react-router-dom's useNavigate. The auth store sets isAuthenticated,
 * which the route guard uses to allow access.
 */
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Mountain, Mail, Lock } from 'lucide-react'
import useAuthStore from '../stores/authStore'
import Button from '../components/ui/Button'

export default function LoginPage() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [errors, setErrors] = useState({})
  const [isSubmitting, setIsSubmitting] = useState(false)
  const login = useAuthStore((s) => s.login)
  const navigate = useNavigate()

  /** Validate form fields before submission. */
  const validate = () => {
    const newErrors = {}
    if (!email.trim()) newErrors.email = 'Email is required'
    else if (!/\S+@\S+\.\S+/.test(email)) newErrors.email = 'Invalid email address'
    if (!password) newErrors.password = 'Password is required'
    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!validate()) return

    setIsSubmitting(true)
    const success = await login(email, password)
    setIsSubmitting(false)

    if (success) {
      navigate('/dashboard')
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-slate-50 via-blue-50 to-teal-50 px-4 dark:from-slate-900 dark:via-slate-900 dark:to-slate-800">
      <div className="w-full max-w-md animate-fade-in-up">
        {/* Logo and welcome text */}
        <div className="mb-8 text-center">
          <div className="mb-4 inline-flex items-center justify-center rounded-2xl bg-primary/10 p-3">
            <Mountain size={32} className="text-primary dark:text-primary-light" />
          </div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
            Welcome to ClaudeRocks
          </h1>
          <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
            Focus on what matters most. Sign in to manage your Big Rocks.
          </p>
        </div>

        {/* Login form card */}
        <div className="rounded-2xl bg-white p-8 shadow-lg dark:bg-slate-800">
          <form onSubmit={handleSubmit} className="space-y-5">
            {/* Email field */}
            <div>
              <label
                htmlFor="login-email"
                className="mb-1.5 block text-sm font-medium text-slate-700 dark:text-slate-300"
              >
                Email
              </label>
              <div className="relative">
                <Mail
                  size={18}
                  className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
                />
                <input
                  id="login-email"
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@company.com"
                  className={`w-full rounded-lg border py-2.5 pl-10 pr-4 text-sm transition-colors
                    focus:outline-none focus:ring-2 focus:ring-primary/50
                    dark:bg-slate-700 dark:text-white dark:border-slate-600
                    ${errors.email ? 'border-red-300' : 'border-slate-300'}`}
                  autoFocus
                />
              </div>
              {errors.email && (
                <p className="mt-1 text-xs text-red-500">{errors.email}</p>
              )}
            </div>

            {/* Password field */}
            <div>
              <label
                htmlFor="login-password"
                className="mb-1.5 block text-sm font-medium text-slate-700 dark:text-slate-300"
              >
                Password
              </label>
              <div className="relative">
                <Lock
                  size={18}
                  className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
                />
                <input
                  id="login-password"
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Enter your password"
                  className={`w-full rounded-lg border py-2.5 pl-10 pr-4 text-sm transition-colors
                    focus:outline-none focus:ring-2 focus:ring-primary/50
                    dark:bg-slate-700 dark:text-white dark:border-slate-600
                    ${errors.password ? 'border-red-300' : 'border-slate-300'}`}
                />
              </div>
              {errors.password && (
                <p className="mt-1 text-xs text-red-500">{errors.password}</p>
              )}
            </div>

            {/* Submit button */}
            <Button
              type="submit"
              className="w-full"
              size="lg"
              disabled={isSubmitting}
            >
              {isSubmitting ? 'Signing in...' : 'Sign In'}
            </Button>
          </form>

          {/* Register link */}
          <p className="mt-6 text-center text-sm text-slate-500 dark:text-slate-400">
            Don't have an account?{' '}
            <Link
              to="/register"
              className="font-medium text-primary hover:text-primary-dark dark:text-primary-light dark:hover:text-blue-300 transition-colors"
            >
              Create one
            </Link>
          </p>
        </div>
      </div>
    </div>
  )
}
