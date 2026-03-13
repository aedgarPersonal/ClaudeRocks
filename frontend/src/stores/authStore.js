/**
 * Auth Store (Zustand)
 *
 * DECISION: Zustand over React Context for global state because:
 * 1. No provider nesting — just import and use
 * 2. Subscriptions are automatic and granular (no unnecessary re-renders)
 * 3. Actions and state live together in one clean object
 *
 * DECISION: The initialize() action is called once on app mount (in App.jsx).
 * It calls GET /api/auth/me to check if the user has a valid session cookie.
 * This is the standard pattern for cookie-based auth — the cookie is HTTP-only
 * so JavaScript can't read it directly; we must ask the server.
 *
 * DECISION: isLoading starts as true because we don't know the auth state
 * until initialize() completes. The app shows a spinner until then.
 */
import { create } from 'zustand'
import * as authApi from '../api/auth'
import { AuthError } from '../api/client'
import toast from 'react-hot-toast'

const useAuthStore = create((set) => ({
  // State
  user: null,
  isLoading: true,       // true until initial auth check completes
  isAuthenticated: false,

  // Actions

  /**
   * Check if user has an active session on app startup.
   * Called once in App.jsx useEffect.
   */
  initialize: async () => {
    try {
      const user = await authApi.getMe()
      set({ user, isAuthenticated: true, isLoading: false })
    } catch (error) {
      // AuthError (401) just means no session — not a real error
      set({ user: null, isAuthenticated: false, isLoading: false })
    }
  },

  /**
   * Log in with email and password.
   * On success the server sets an HTTP-only cookie automatically.
   */
  login: async (email, password) => {
    try {
      const user = await authApi.login(email, password)
      set({ user, isAuthenticated: true })
      toast.success('Welcome back!')
      return true
    } catch (error) {
      toast.error(error.message || 'Login failed')
      return false
    }
  },

  /**
   * Register a new account.
   * On success the server sets the session cookie automatically.
   */
  register: async (data) => {
    try {
      const user = await authApi.register(data)
      set({ user, isAuthenticated: true })
      toast.success('Account created successfully!')
      return true
    } catch (error) {
      toast.error(error.message || 'Registration failed')
      return false
    }
  },

  /**
   * Log out — clears the session cookie server-side.
   */
  logout: async () => {
    try {
      await authApi.logout()
    } catch (error) {
      // Even if the logout API fails, clear local state
      console.error('Logout error:', error)
    }
    set({ user: null, isAuthenticated: false })
    toast.success('Logged out')
  },
}))

export default useAuthStore
