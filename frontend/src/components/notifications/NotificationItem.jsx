/**
 * Single Notification Row
 *
 * DECISION: Unread notifications get a left blue border and slightly
 * different background to draw the eye. This is a standard pattern
 * (like email clients) that communicates state without being intrusive.
 *
 * DECISION: We show the similarity score as a badge when present,
 * because the core value proposition of the app is discovering
 * aligned priorities within the organization.
 */
import clsx from 'clsx'
import { formatRelativeTime, formatScore } from '../../lib/formatters'

export default function NotificationItem({ notification }) {
  const isUnread = !notification.read

  return (
    <div
      className={clsx(
        'flex items-start gap-3 rounded-lg border px-4 py-3 transition-colors',
        isUnread
          ? 'border-l-4 border-l-primary border-t-slate-100 border-r-slate-100 border-b-slate-100 bg-blue-50/50 dark:bg-blue-900/10 dark:border-t-slate-700 dark:border-r-slate-700 dark:border-b-slate-700'
          : 'border-slate-100 bg-white dark:border-slate-700 dark:bg-slate-800'
      )}
    >
      {/* Notification content */}
      <div className="flex-1 min-w-0">
        <p
          className={clsx(
            'text-sm leading-relaxed',
            isUnread
              ? 'font-medium text-slate-900 dark:text-white'
              : 'text-slate-600 dark:text-slate-400'
          )}
        >
          {notification.message}
        </p>

        {/* Metadata row: similarity score + timestamp */}
        <div className="mt-1.5 flex items-center gap-3">
          {/* Similarity score badge (if present) */}
          {notification.similarity_score != null && (
            <span
              className={clsx(
                'inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium',
                notification.similarity_score >= 0.3
                  ? 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-300'
                  : 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-300'
              )}
            >
              {formatScore(notification.similarity_score)} match
            </span>
          )}

          {/* Relative timestamp */}
          <span className="text-xs text-slate-400 dark:text-slate-500">
            {formatRelativeTime(notification.created_at)}
          </span>
        </div>
      </div>

      {/* Unread indicator dot */}
      {isUnread && (
        <div className="mt-1.5 h-2 w-2 flex-shrink-0 rounded-full bg-primary" />
      )}
    </div>
  )
}
