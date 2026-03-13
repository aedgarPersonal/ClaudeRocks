/**
 * Rocks API Functions
 *
 * DECISION: The date parameter for getRocks defaults to today (ISO format)
 * so callers don't need to compute it themselves. The backend uses this
 * to filter rocks by their creation date.
 */
import { apiClient } from './client'

/**
 * Fetch rocks for the given date (defaults to today).
 * @param {string} [date] - ISO date string YYYY-MM-DD
 */
export function getRocks(date) {
  const dateParam = date || new Date().toISOString().split('T')[0]
  return apiClient(`/api/rocks?date=${dateParam}`)
}

/**
 * Create a new rock.
 * @param {object} data - { title, description, visibility, rock_number }
 */
export function createRock(data) {
  return apiClient('/api/rocks', {
    method: 'POST',
    body: data,
  })
}

/**
 * Update an existing rock.
 * @param {string} id   - Rock UUID
 * @param {object} data - Partial fields: { title?, description?, visibility? }
 */
export function updateRock(id, data) {
  return apiClient(`/api/rocks/${id}`, {
    method: 'PUT',
    body: data,
  })
}

/**
 * Delete a rock.
 * @param {string} id - Rock UUID
 */
export function deleteRock(id) {
  return apiClient(`/api/rocks/${id}`, {
    method: 'DELETE',
  })
}

/**
 * Fetch the organization-wide explore feed.
 * Returns an array of { user, rocks, matches } objects.
 */
export function getExplore() {
  return apiClient('/api/explore')
}
