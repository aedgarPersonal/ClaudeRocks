/**
 * Notifications Page
 *
 * DECISION: Fetches the full notification list on mount (not just the
 * count that the navbar polls). This gives the user the complete picture.
 *
 * DECISION: "Mark All Read" is a single action at the top — we don't
 * support marking individual notifications as read because the API
 * only provides a batch "mark all read" endpoint. This keeps things simple.
 *
 * DECISION: After marking all as read, we also reset the unread count
 * in the notification store so the navbar badge updates immediately.
 */
import { useEffect } from 'react'
import { Bell, CheckCheck } from 'lucide-react'
import useNotificationStore from '../stores/notificationStore'
import Button from '../components/ui/Button'
import LoadingSpinner from '../components/ui/LoadingSpinner'
import EmptyState from '../components/ui/EmptyState'
import NotificationItem from '../components/notifications/NotificationItem'

export default function NotificationsPage() {
  const {
    notifications,
    unreadCount,
    isLoading,
    fetchNotifications,
    markAllRead,
  } = useNotificationStore()

  useEffect(() => {
    fetchNotifications()
  }, [fetchNotifications])

  if (isLoading) {
    return <LoadingSpinner text="Loading notifications..." />
  }

  return (
    <div className="animate-fade-in-up">
      {/* Page header with "Mark All Read" action */}
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
            Notifications
          </h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            {unreadCount > 0
              ? `${unreadCount} unread notification${unreadCount !== 1 ? 's' : ''}`
              : 'All caught up!'}
          </p>
        </div>

        {/* Only show "Mark All Read" when there are unread notifications */}
        {unreadCount > 0 && (
          <Button variant="secondary" size="sm" onClick={markAllRead}>
            <CheckCheck size={16} />
            Mark All Read
          </Button>
        )}
      </div>

      {/* Notification list or empty state */}
      {notifications.length === 0 ? (
        <EmptyState
          icon={Bell}
          title="No notifications yet"
          description="When someone in your organization creates a rock that aligns with yours, you'll be notified here."
        />
      ) : (
        <div className="space-y-2">
          {notifications.map((notification) => (
            <NotificationItem
              key={notification.id}
              notification={notification}
            />
          ))}
        </div>
      )}
    </div>
  )
}
