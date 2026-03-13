/**
 * Notification Store (Zustand)
 *
 * DECISION: We track both the full notification list and an unreadCount
 * separately. The unread count is polled frequently (for the navbar badge)
 * but the full list is only fetched when the user visits the notifications page.
 * This reduces unnecessary data transfer.
 */
import { create } from 'zustand'
import * as notifApi from '../api/notifications'
import toast from 'react-hot-toast'

const useNotificationStore = create((set) => ({
  // State
  notifications: [],
  unreadCount: 0,
  isLoading: false,

  // Actions

  /** Fetch the full notification list (for the notifications page). */
  fetchNotifications: async () => {
    set({ isLoading: true })
    try {
      const notifications = await notifApi.getNotifications()
      set({ notifications, isLoading: false })
    } catch (error) {
      toast.error('Failed to load notifications')
      set({ isLoading: false })
    }
  },

  /**
   * Fetch just the unread count (lightweight, for polling).
   * This runs every 30s via useNotificationPolling hook.
   * Errors are silently ignored to avoid spamming the user with toasts.
   */
  fetchUnreadCount: async () => {
    try {
      const data = await notifApi.getUnreadCount()
      set({ unreadCount: data.count })
    } catch (error) {
      // Silently ignore — polling errors shouldn't disrupt the user
    }
  },

  /** Mark all notifications as read. */
  markAllRead: async () => {
    try {
      await notifApi.markAllRead()
      set({ unreadCount: 0 })
      // Also update the local list to reflect read status
      set((state) => ({
        notifications: state.notifications.map((n) => ({ ...n, read: true })),
      }))
      toast.success('All notifications marked as read')
    } catch (error) {
      toast.error('Failed to mark notifications as read')
    }
  },
}))

export default useNotificationStore
