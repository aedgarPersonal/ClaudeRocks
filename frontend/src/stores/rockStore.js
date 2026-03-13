/**
 * Rock Store (Zustand)
 *
 * DECISION: Rocks are stored as a flat array. The UI maps them by
 * rock_number (1, 2, 3) to fill the three daily slots. This keeps the
 * store simple — slot logic belongs in the view layer.
 *
 * DECISION: After create/update/delete, we re-fetch the full list from
 * the server rather than optimistically updating local state. This
 * guarantees consistency with the server and avoids subtle bugs with
 * stale data. The cost is one extra network round-trip, which is
 * acceptable for a productivity app with low write frequency.
 */
import { create } from 'zustand'
import * as rocksApi from '../api/rocks'
import toast from 'react-hot-toast'

const useRockStore = create((set, get) => ({
  // State
  rocks: [],
  isLoading: false,

  // Actions

  /** Fetch today's rocks (or for a specific date). */
  fetchRocks: async (date) => {
    set({ isLoading: true })
    try {
      const rocks = await rocksApi.getRocks(date)
      set({ rocks, isLoading: false })
    } catch (error) {
      toast.error('Failed to load rocks')
      set({ isLoading: false })
    }
  },

  /** Create a new rock and refresh the list. */
  createRock: async (data) => {
    try {
      await rocksApi.createRock(data)
      toast.success('Rock created!')
      // Re-fetch to stay in sync with the server
      await get().fetchRocks()
      return true
    } catch (error) {
      toast.error(error.message || 'Failed to create rock')
      return false
    }
  },

  /** Update an existing rock and refresh the list. */
  updateRock: async (id, data) => {
    try {
      await rocksApi.updateRock(id, data)
      toast.success('Rock updated!')
      await get().fetchRocks()
      return true
    } catch (error) {
      toast.error(error.message || 'Failed to update rock')
      return false
    }
  },

  /** Delete a rock and refresh the list. */
  deleteRock: async (id) => {
    try {
      await rocksApi.deleteRock(id)
      toast.success('Rock deleted')
      await get().fetchRocks()
      return true
    } catch (error) {
      toast.error(error.message || 'Failed to delete rock')
      return false
    }
  },
}))

export default useRockStore
