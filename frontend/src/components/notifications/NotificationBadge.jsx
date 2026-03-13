/**
 * Notification Badge Component
 *
 * DECISION: A small red circle showing the unread notification count.
 * Positioned inline (not absolutely) within the nav link text flow.
 * Only renders when count > 0 to avoid visual noise.
 *
 * DECISION: Caps the displayed number at "99+" to prevent the badge
 * from becoming too wide with large numbers.
 */
export default function NotificationBadge({ count }) {
  if (!count || count <= 0) return null

  return (
    <span className="inline-flex items-center justify-center min-w-[18px] h-[18px] rounded-full bg-red-500 px-1 text-[10px] font-bold text-white leading-none">
      {count > 99 ? '99+' : count}
    </span>
  )
}
