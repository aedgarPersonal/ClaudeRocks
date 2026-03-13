/**
 * Auth API Functions
 *
 * DECISION: Each function maps 1:1 to a backend endpoint, keeping the API
 * layer dead-simple. Business logic (updating stores, redirecting) lives
 * in the Zustand auth store, not here.
 *
 * DECISION: We pass the full body object to apiClient, which handles
 * JSON.stringify and credentials automatically.
 */
import { apiClient } from './client'

/**
 * Log in with email and password.
 * Sets an HTTP-only session cookie on success.
 */
export function login(email, password) {
  return apiClient('/api/auth/login', {
    method: 'POST',
    body: { email, password },
  })
}

/**
 * Register a new account.
 * @param {object} data - { email, password, full_name, organization }
 */
export function register(data) {
  return apiClient('/api/auth/register', {
    method: 'POST',
    body: data,
  })
}

/**
 * Log out — clears the session cookie server-side.
 */
export function logout() {
  return apiClient('/api/auth/logout', {
    method: 'POST',
  })
}

/**
 * Fetch the currently authenticated user.
 * Returns user object or throws AuthError if not logged in.
 */
export function getMe() {
  return apiClient('/api/auth/me')
}
