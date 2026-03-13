/**
 * 404 Not Found Page
 *
 * DECISION: A simple, friendly 404 page with a link back to the dashboard.
 * Keeps the user oriented and provides a clear path forward.
 */
import { Link } from 'react-router-dom'
import { Mountain } from 'lucide-react'
import Button from '../components/ui/Button'

export default function NotFoundPage() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-slate-50 px-4 dark:bg-slate-900">
      <div className="text-center animate-fade-in-up">
        {/* Icon */}
        <div className="mb-6 inline-flex items-center justify-center rounded-2xl bg-slate-100 p-4 dark:bg-slate-800">
          <Mountain size={40} className="text-slate-400" />
        </div>

        {/* 404 heading */}
        <h1 className="mb-2 text-6xl font-bold text-slate-300 dark:text-slate-700">
          404
        </h1>
        <h2 className="mb-2 text-xl font-semibold text-slate-900 dark:text-white">
          Page Not Found
        </h2>
        <p className="mb-8 text-sm text-slate-500 dark:text-slate-400">
          The page you're looking for doesn't exist or has been moved.
        </p>

        {/* Back to dashboard */}
        <Link to="/dashboard">
          <Button>Go to Dashboard</Button>
        </Link>
      </div>
    </div>
  )
}
