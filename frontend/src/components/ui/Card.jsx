/**
 * Card Component
 *
 * DECISION: A simple wrapper that provides consistent card styling
 * (background, border radius, shadow, dark mode). Using a component
 * for this prevents copy-pasting the same utility classes everywhere
 * and ensures visual consistency.
 *
 * DECISION: The caller can override or extend styles via className.
 */
import clsx from 'clsx'

export default function Card({ children, className, ...props }) {
  return (
    <div
      className={clsx(
        'rounded-xl bg-white p-6 shadow-sm',
        'border border-slate-100',
        'dark:bg-slate-800 dark:border-slate-700',
        'transition-colors duration-200',
        className
      )}
      {...props}
    >
      {children}
    </div>
  )
}
