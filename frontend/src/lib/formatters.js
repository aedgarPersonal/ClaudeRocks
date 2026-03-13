/**
 * Formatting Utilities
 *
 * DECISION: We implement formatRelativeTime manually instead of pulling
 * in a library like date-fns or dayjs. The logic is small enough to own,
 * and it avoids adding bundle weight for a single function.
 *
 * DECISION: formatDate uses Intl.DateTimeFormat, which is built into every
 * modern browser and respects locale conventions automatically.
 */

/**
 * Convert an ISO date string to a human-friendly relative time.
 * Examples: "just now", "5 minutes ago", "2 hours ago", "3 days ago"
 *
 * @param {string} dateStr - ISO 8601 date string from the API
 * @returns {string} Human-readable relative time
 */
export function formatRelativeTime(dateStr) {
  const date = new Date(dateStr)
  const now = new Date()
  const diffMs = now - date
  const diffSeconds = Math.floor(diffMs / 1000)
  const diffMinutes = Math.floor(diffSeconds / 60)
  const diffHours = Math.floor(diffMinutes / 60)
  const diffDays = Math.floor(diffHours / 24)

  if (diffSeconds < 60) return 'just now'
  if (diffMinutes < 60) return `${diffMinutes} minute${diffMinutes !== 1 ? 's' : ''} ago`
  if (diffHours < 24) return `${diffHours} hour${diffHours !== 1 ? 's' : ''} ago`
  if (diffDays < 30) return `${diffDays} day${diffDays !== 1 ? 's' : ''} ago`

  // For older dates, fall back to a formatted date
  return formatDate(dateStr)
}

/**
 * Format an ISO date string as a long-form date.
 * Example: "March 13, 2026"
 *
 * @param {string} dateStr - ISO 8601 date string
 * @returns {string} Formatted date
 */
export function formatDate(dateStr) {
  return new Date(dateStr).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  })
}

/**
 * Format a similarity score (0..1 float) as a percentage string.
 * Example: 0.45 → "45%"
 *
 * @param {number} score - Similarity score between 0 and 1
 * @returns {string} Percentage string
 */
export function formatScore(score) {
  return `${Math.round(score * 100)}%`
}
