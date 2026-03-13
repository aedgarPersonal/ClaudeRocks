/**
 * Notifications API Functions
 *
 * DECISION: getUnreadCount returns just the count (number) for the navbar
 * badge. It's a lightweight endpoint designed for polling — no need to
 * fetch the full notification list just to show a badge number.
 */
import { apiClient } from './client'

/** Fetch the full list of notifications for the current user. */
export function getNotifications() {
  return apiClient('/api/notifications')
}

/** Fetch only the unread notification count (lightweight, for polling). */
export function getUnreadCount() {
  return apiClient('/api/notifications/count')
}

/** Mark all notifications as read. */
export function markAllRead() {
  return apiClient('/api/notifications/read-all', {
    method: 'POST',
  })
}
