/**
 * Empty State Component
 *
 * DECISION: A standardized "nothing here yet" UI pattern that shows an
 * icon, title, description, and optional action button. Used on pages
 * like Explore (no org rocks) and Notifications (no notifications).
 *
 * DECISION: The icon prop accepts a Lucide React component reference
 * (not an instance). We render it with consistent sizing and color.
 */
import clsx from 'clsx'

export default function EmptyState({
  icon: Icon,
  title,
  description,
  action,
  className,
}) {
  return (
    <div
      className={clsx(
        'flex flex-col items-center justify-center py-16 text-center',
        className
      )}
    >
      {/* Icon rendered from the passed component reference */}
      {Icon && (
        <div className="mb-4 rounded-2xl bg-slate-100 p-4 dark:bg-slate-700">
          <Icon size={32} className="text-slate-400 dark:text-slate-500" />
        </div>
      )}

      <h3 className="mb-2 text-lg font-semibold text-slate-700 dark:text-slate-300">
        {title}
      </h3>

      {description && (
        <p className="mb-6 max-w-sm text-sm text-slate-500 dark:text-slate-400">
          {description}
        </p>
      )}

      {/* Optional action — typically a Button component */}
      {action && <div>{action}</div>}
    </div>
  )
}
