/**
 * Reusable Button Component
 *
 * DECISION: We use a variant + size pattern (inspired by shadcn/ui) to keep
 * button styling consistent across the app. All styling is done with
 * Tailwind utility classes — no CSS files needed.
 *
 * DECISION: clsx merges class names conditionally, so the caller can pass
 * additional className props that layer on top of the variant styles.
 *
 * DECISION: We forward all extra props (...props) to the native <button>
 * so callers can add onClick, disabled, type, aria-label, etc. naturally.
 */
import clsx from 'clsx'

/**
 * Tailwind class maps for each visual variant.
 * Each variant defines its normal, hover, focus, and disabled states.
 */
const variants = {
  primary:
    'bg-primary text-white hover:bg-primary-dark focus:ring-primary/50 disabled:bg-blue-300',
  secondary:
    'bg-slate-200 text-slate-700 hover:bg-slate-300 focus:ring-slate-400/50 dark:bg-slate-700 dark:text-slate-200 dark:hover:bg-slate-600',
  danger:
    'bg-red-600 text-white hover:bg-red-700 focus:ring-red-500/50 disabled:bg-red-300',
  ghost:
    'bg-transparent text-slate-600 hover:bg-slate-100 focus:ring-slate-400/50 dark:text-slate-300 dark:hover:bg-slate-700',
}

/** Size presets controlling padding and font size. */
const sizes = {
  sm: 'px-3 py-1.5 text-sm',
  md: 'px-4 py-2 text-sm',
  lg: 'px-6 py-3 text-base',
}

export default function Button({
  children,
  variant = 'primary',
  size = 'md',
  className,
  ...props
}) {
  return (
    <button
      className={clsx(
        // Base styles shared by all buttons
        'inline-flex items-center justify-center gap-2 rounded-lg font-medium',
        'transition-all duration-200 ease-in-out',
        'focus:outline-none focus:ring-2 focus:ring-offset-2',
        'disabled:cursor-not-allowed disabled:opacity-60',
        'dark:focus:ring-offset-slate-900',
        // Variant and size classes
        variants[variant],
        sizes[size],
        // Caller-provided overrides
        className
      )}
      {...props}
    >
      {children}
    </button>
  )
}
