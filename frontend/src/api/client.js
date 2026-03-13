/**
 * API Client — Thin fetch wrapper for all backend communication.
 *
 * DECISION: We use native fetch (not axios) to keep the bundle small.
 * A thin wrapper centralizes headers, credentials, and error handling.
 *
 * DECISION: credentials: "include" is mandatory on EVERY request because
 * the backend uses HTTP-only cookies for session auth. Without this flag,
 * the browser silently strips the cookie and the server returns 401.
 *
 * DECISION: We throw a special AuthError on 401 so calling code can
 * distinguish "not logged in" from other failures and redirect accordingly.
 */

/** Custom error class for authentication failures (HTTP 401). */
export class AuthError extends Error {
  constructor(message = 'Not authenticated') {
    super(message)
    this.name = 'AuthError'
  }
}

/**
 * Core fetch wrapper.
 *
 * @param {string} endpoint - API path (e.g. "/api/rocks")
 * @param {object} options  - Standard fetch options (method, body, etc.)
 * @returns {Promise<any>}  - Parsed JSON, or null for 204 No Content
 * @throws {AuthError}      - When the server responds with 401
 * @throws {Error}          - For all other HTTP errors
 */
export async function apiClient(endpoint, options = {}) {
  const config = {
    // IMPORTANT: "include" sends cookies cross-origin — required for session auth
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
    ...options,
  }

  // If the body is an object, serialize it to JSON automatically
  if (config.body && typeof config.body === 'object') {
    config.body = JSON.stringify(config.body)
  }

  const response = await fetch(endpoint, config)

  // 204 No Content — nothing to parse (e.g. successful DELETE)
  if (response.status === 204) {
    return null
  }

  // 401 Unauthorized — session expired or user not logged in
  if (response.status === 401) {
    throw new AuthError()
  }

  // Parse the JSON body for both success and error responses
  const data = await response.json().catch(() => null)

  if (!response.ok) {
    // The backend returns { detail: "..." } for validation / business errors
    const message = data?.detail || data?.message || `Request failed (${response.status})`
    throw new Error(message)
  }

  return data
}
