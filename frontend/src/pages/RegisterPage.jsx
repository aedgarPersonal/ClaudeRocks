/**
 * Registration Page
 *
 * DECISION: Mirrors the login page layout for visual consistency.
 * Additional fields: full_name (required) and organization (optional).
 *
 * DECISION: The organization field is optional because some users may
 * be individual contributors or may want to set it up later. The backend
 * allows null/empty organization values.
 */
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Mountain, Mail, Lock, User, Building2 } from 'lucide-react'
import useAuthStore from '../stores/authStore'
import Button from '../components/ui/Button'

export default function RegisterPage() {
  const [form, setForm] = useState({
    email: '',
    password: '',
    full_name: '',
    organization: '',
  })
  const [errors, setErrors] = useState({})
  const [isSubmitting, setIsSubmitting] = useState(false)
  const register = useAuthStore((s) => s.register)
  const navigate = useNavigate()

  /** Update a single form field. */
  const updateField = (field, value) => {
    setForm((prev) => ({ ...prev, [field]: value }))
  }

  /** Validate all fields before submission. */
  const validate = () => {
    const newErrors = {}
    if (!form.full_name.trim()) newErrors.full_name = 'Name is required'
    if (!form.email.trim()) newErrors.email = 'Email is required'
    else if (!/\S+@\S+\.\S+/.test(form.email)) newErrors.email = 'Invalid email address'
    if (!form.password) newErrors.password = 'Password is required'
    else if (form.password.length < 6) newErrors.password = 'Password must be at least 6 characters'
    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!validate()) return

    setIsSubmitting(true)
    const success = await register(form)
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
            Join ClaudeRocks
          </h1>
          <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
            Start focusing on your Big Rocks today.
          </p>
        </div>

        {/* Registration form card */}
        <div className="rounded-2xl bg-white p-8 shadow-lg dark:bg-slate-800">
          <form onSubmit={handleSubmit} className="space-y-4">
            {/* Full name field */}
            <div>
              <label
                htmlFor="reg-name"
                className="mb-1.5 block text-sm font-medium text-slate-700 dark:text-slate-300"
              >
                Full Name <span className="text-red-500">*</span>
              </label>
              <div className="relative">
                <User
                  size={18}
                  className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
                />
                <input
                  id="reg-name"
                  type="text"
                  value={form.full_name}
                  onChange={(e) => updateField('full_name', e.target.value)}
                  placeholder="Jane Smith"
                  className={`w-full rounded-lg border py-2.5 pl-10 pr-4 text-sm transition-colors
                    focus:outline-none focus:ring-2 focus:ring-primary/50
                    dark:bg-slate-700 dark:text-white dark:border-slate-600
                    ${errors.full_name ? 'border-red-300' : 'border-slate-300'}`}
                  autoFocus
                />
              </div>
              {errors.full_name && (
                <p className="mt-1 text-xs text-red-500">{errors.full_name}</p>
              )}
            </div>

            {/* Email field */}
            <div>
              <label
                htmlFor="reg-email"
                className="mb-1.5 block text-sm font-medium text-slate-700 dark:text-slate-300"
              >
                Email <span className="text-red-500">*</span>
              </label>
              <div className="relative">
                <Mail
                  size={18}
                  className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
                />
                <input
                  id="reg-email"
                  type="email"
                  value={form.email}
                  onChange={(e) => updateField('email', e.target.value)}
                  placeholder="jane@company.com"
                  className={`w-full rounded-lg border py-2.5 pl-10 pr-4 text-sm transition-colors
                    focus:outline-none focus:ring-2 focus:ring-primary/50
                    dark:bg-slate-700 dark:text-white dark:border-slate-600
                    ${errors.email ? 'border-red-300' : 'border-slate-300'}`}
                />
              </div>
              {errors.email && (
                <p className="mt-1 text-xs text-red-500">{errors.email}</p>
              )}
            </div>

            {/* Password field */}
            <div>
              <label
                htmlFor="reg-password"
                className="mb-1.5 block text-sm font-medium text-slate-700 dark:text-slate-300"
              >
                Password <span className="text-red-500">*</span>
              </label>
              <div className="relative">
                <Lock
                  size={18}
                  className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
                />
                <input
                  id="reg-password"
                  type="password"
                  value={form.password}
                  onChange={(e) => updateField('password', e.target.value)}
                  placeholder="At least 6 characters"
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

            {/* Organization field (optional) */}
            <div>
              <label
                htmlFor="reg-org"
                className="mb-1.5 block text-sm font-medium text-slate-700 dark:text-slate-300"
              >
                Organization <span className="text-xs text-slate-400">(optional)</span>
              </label>
              <div className="relative">
                <Building2
                  size={18}
                  className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
                />
                <input
                  id="reg-org"
                  type="text"
                  value={form.organization}
                  onChange={(e) => updateField('organization', e.target.value)}
                  placeholder="Acme Corp"
                  className="w-full rounded-lg border border-slate-300 py-2.5 pl-10 pr-4 text-sm transition-colors
                    focus:outline-none focus:ring-2 focus:ring-primary/50
                    dark:bg-slate-700 dark:text-white dark:border-slate-600"
                />
              </div>
            </div>

            {/* Submit button */}
            <Button
              type="submit"
              className="w-full"
              size="lg"
              disabled={isSubmitting}
            >
              {isSubmitting ? 'Creating account...' : 'Create Account'}
            </Button>
          </form>

          {/* Login link */}
          <p className="mt-6 text-center text-sm text-slate-500 dark:text-slate-400">
            Already have an account?{' '}
            <Link
              to="/login"
              className="font-medium text-primary hover:text-primary-dark dark:text-primary-light dark:hover:text-blue-300 transition-colors"
            >
              Sign in
            </Link>
          </p>
        </div>
      </div>
    </div>
  )
}
