/**
 * Loading Spinner Component
 *
 * DECISION: A centered spinner with optional descriptive text. Used for
 * full-page loading states (auth initialization) and section-level loading
 * (fetching rocks, notifications).
 *
 * DECISION: The spinner uses CSS animation (animate-spin) from Tailwind
 * rather than a GIF or SVG animation library — keeps the bundle tiny.
 */
import clsx from 'clsx'

export default function LoadingSpinner({ text, className }) {
  return (
    <div
      className={clsx(
        'flex flex-col items-center justify-center gap-3 py-12',
        className
      )}
    >
      {/* Spinning circle using Tailwind's border trick */}
      <div className="h-8 w-8 animate-spin rounded-full border-4 border-slate-200 border-t-primary dark:border-slate-700 dark:border-t-primary-light" />
      {text && (
        <p className="text-sm text-slate-500 dark:text-slate-400">{text}</p>
      )}
    </div>
  )
}
