/**
 * Application Constants
 *
 * DECISION: Centralizing magic numbers here prevents duplication and
 * makes it easy to adjust limits across the entire app from one place.
 */

/** Maximum number of Big Rocks a user can set per day. */
export const MAX_ROCKS = 3

/**
 * Polling interval (ms) for checking unread notification count.
 * 30 seconds balances responsiveness with server load.
 */
export const POLL_INTERVAL = 30000
