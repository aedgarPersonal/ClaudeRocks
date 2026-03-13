/**
 * Explore Page
 *
 * DECISION: This page fetches the organization-wide explore feed on mount
 * and displays each user's public rocks in a responsive grid.
 *
 * DECISION: We use the getExplore() API function instead of getRocks()
 * because the explore endpoint returns enriched data: user info, their
 * public rocks, and similarity match scores against the current user's rocks.
 *
 * DECISION: We show an empty state when no data is returned (e.g., the
 * user is the only one in their org, or no one has public rocks yet).
 */
import { useEffect, useState } from 'react'
import { Compass } from 'lucide-react'
import * as rocksApi from '../api/rocks'
import toast from 'react-hot-toast'
import LoadingSpinner from '../components/ui/LoadingSpinner'
import EmptyState from '../components/ui/EmptyState'
import UserRocksCard from '../components/explore/UserRocksCard'

export default function ExplorePage() {
  const [exploreData, setExploreData] = useState([])
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    async function fetchExplore() {
      try {
        const data = await rocksApi.getExplore()
        setExploreData(data)
      } catch (error) {
        toast.error('Failed to load explore data')
      } finally {
        setIsLoading(false)
      }
    }
    fetchExplore()
  }, [])

  if (isLoading) {
    return <LoadingSpinner text="Loading organization rocks..." />
  }

  return (
    <div className="animate-fade-in-up">
      {/* Page header */}
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
          Explore
        </h1>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
          See what your organization is focused on and discover aligned priorities.
        </p>
      </div>

      {/* Content: grid of user cards or empty state */}
      {exploreData.length === 0 ? (
        <EmptyState
          icon={Compass}
          title="No rocks to explore yet"
          description="When others in your organization create public rocks, they'll appear here. You'll also see how their priorities align with yours."
        />
      ) : (
        <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
          {exploreData.map((userData) => (
            <UserRocksCard key={userData.user.id} userData={userData} />
          ))}
        </div>
      )}
    </div>
  )
}
