/**
 * Dashboard Page
 *
 * DECISION: Two-column responsive layout — rocks on the left (primary
 * content), stats/CTAs on the right (sidebar). On mobile, it stacks
 * vertically with rocks on top.
 *
 * DECISION: We show all 3 slots (filled or empty) to make the "3 Big
 * Rocks" concept visually obvious. Empty slots are interactive — clicking
 * them opens the create modal with the slot number pre-selected.
 *
 * DECISION: The dashboard fetches rocks on mount. We use useEffect with
 * an empty dependency array to ensure it only runs once.
 *
 * DECISION: Stats cards provide at-a-glance context without requiring
 * the user to navigate elsewhere: how many rocks are set, how many
 * notifications are unread, and a link to explore.
 */
import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Target, Bell, Compass, BarChart3 } from 'lucide-react'
import useRockStore from '../stores/rockStore'
import useNotificationStore from '../stores/notificationStore'
import useAuthStore from '../stores/authStore'
import { MAX_ROCKS } from '../lib/constants'
import { formatDate } from '../lib/formatters'
import Card from '../components/ui/Card'
import LoadingSpinner from '../components/ui/LoadingSpinner'
import Modal from '../components/ui/Modal'
import RockCard from '../components/rocks/RockCard'
import RockSlot from '../components/rocks/RockSlot'
import RockForm from '../components/rocks/RockForm'

export default function DashboardPage() {
  const { rocks, isLoading, fetchRocks, createRock } = useRockStore()
  const unreadCount = useNotificationStore((s) => s.unreadCount)
  const user = useAuthStore((s) => s.user)
  const navigate = useNavigate()

  // Modal state for quick-add
  const [showCreateModal, setShowCreateModal] = useState(false)
  const [selectedSlot, setSelectedSlot] = useState(null)

  useEffect(() => {
    fetchRocks()
  }, [fetchRocks])

  /**
   * Build an array of 3 slots. Each slot either contains a rock
   * (matched by rock_number) or is null (empty).
   */
  const slots = [1, 2, 3].map((num) => ({
    number: num,
    rock: rocks.find((r) => r.rock_number === num) || null,
  }))

  const handleSlotClick = (slotNumber) => {
    setSelectedSlot(slotNumber)
    setShowCreateModal(true)
  }

  const handleCreateSubmit = async (data) => {
    const success = await createRock(data)
    if (success) {
      setShowCreateModal(false)
      setSelectedSlot(null)
    }
    return success
  }

  /** Numbers already used by existing rocks (for form validation). */
  const existingNumbers = rocks.map((r) => r.rock_number)

  const today = formatDate(new Date().toISOString())

  if (isLoading) {
    return <LoadingSpinner text="Loading your rocks..." />
  }

  return (
    <div className="animate-fade-in-up">
      {/* Page header */}
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
          Dashboard
        </h1>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
          {today} — What are your Big Rocks today, {user?.full_name?.split(' ')[0]}?
        </p>
      </div>

      {/* Two-column layout: rocks + sidebar */}
      <div className="grid gap-6 lg:grid-cols-3">
        {/* Left column: Rock slots (takes 2/3 width on desktop) */}
        <div className="space-y-4 lg:col-span-2">
          <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-400 dark:text-slate-500">
            Today's Big Rocks
          </h2>

          {slots.map(({ number, rock }) =>
            rock ? (
              <RockCard key={rock.id} rock={rock} />
            ) : (
              <RockSlot
                key={`slot-${number}`}
                number={number}
                onClick={() => handleSlotClick(number)}
              />
            )
          )}
        </div>

        {/* Right sidebar: stats and CTAs */}
        <div className="space-y-4">
          {/* Progress card */}
          <Card>
            <div className="flex items-center gap-3">
              <div className="rounded-lg bg-primary/10 p-2">
                <BarChart3 size={20} className="text-primary dark:text-primary-light" />
              </div>
              <div>
                <p className="text-2xl font-bold text-slate-900 dark:text-white">
                  {rocks.length}/{MAX_ROCKS}
                </p>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  Rocks set today
                </p>
              </div>
            </div>
            {/* Progress bar */}
            <div className="mt-3 h-2 rounded-full bg-slate-100 dark:bg-slate-700">
              <div
                className="h-2 rounded-full bg-primary transition-all duration-500"
                style={{ width: `${(rocks.length / MAX_ROCKS) * 100}%` }}
              />
            </div>
          </Card>

          {/* Unread notifications card */}
          <Card
            className="cursor-pointer hover:shadow-md transition-shadow"
            onClick={() => navigate('/notifications')}
          >
            <div className="flex items-center gap-3">
              <div className="rounded-lg bg-amber-100 p-2 dark:bg-amber-900/30">
                <Bell size={20} className="text-amber-600 dark:text-amber-400" />
              </div>
              <div>
                <p className="text-2xl font-bold text-slate-900 dark:text-white">
                  {unreadCount}
                </p>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  Unread notifications
                </p>
              </div>
            </div>
          </Card>

          {/* Explore CTA card */}
          <Card
            className="cursor-pointer hover:shadow-md transition-shadow"
            onClick={() => navigate('/explore')}
          >
            <div className="flex items-center gap-3">
              <div className="rounded-lg bg-teal-100 p-2 dark:bg-teal-900/30">
                <Compass size={20} className="text-teal-600 dark:text-teal-400" />
              </div>
              <div>
                <p className="text-sm font-semibold text-slate-900 dark:text-white">
                  Explore
                </p>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  See what your team is focused on
                </p>
              </div>
            </div>
          </Card>
        </div>
      </div>

      {/* Quick-add modal */}
      <Modal
        isOpen={showCreateModal}
        onClose={() => {
          setShowCreateModal(false)
          setSelectedSlot(null)
        }}
        title={selectedSlot ? `Add Rock #${selectedSlot}` : 'Add a Rock'}
      >
        <RockForm
          lockedSlot={selectedSlot}
          existingNumbers={existingNumbers}
          onSubmit={handleCreateSubmit}
          onCancel={() => {
            setShowCreateModal(false)
            setSelectedSlot(null)
          }}
        />
      </Modal>
    </div>
  )
}
