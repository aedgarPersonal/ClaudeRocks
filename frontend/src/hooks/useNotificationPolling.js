/**
 * Notification Polling Hook
 *
 * DECISION: We use setInterval-based polling instead of WebSockets for
 * simplicity. For a productivity app with low-frequency notifications,
 * polling every 30 seconds is perfectly adequate and avoids the complexity
 * of maintaining WebSocket connections.
 *
 * DECISION: We fetch the count immediately on mount (not just after the
 * first interval) so the badge is accurate as soon as the user sees the nav.
 *
 * DECISION: The cleanup function clears the interval, preventing memory
 * leaks when the component unmounts (e.g., user logs out).
 */
import { useEffect } from 'react'
import useNotificationStore from '../stores/notificationStore'
import { POLL_INTERVAL } from '../lib/constants'

export function useNotificationPolling() {
  const fetchUnreadCount = useNotificationStore((s) => s.fetchUnreadCount)

  useEffect(() => {
    // Fetch immediately on mount
    fetchUnreadCount()

    // Then poll at the configured interval (30s)
    const intervalId = setInterval(fetchUnreadCount, POLL_INTERVAL)

    // Cleanup: stop polling when the layout unmounts (logout, etc.)
    return () => clearInterval(intervalId)
  }, [fetchUnreadCount])
}
