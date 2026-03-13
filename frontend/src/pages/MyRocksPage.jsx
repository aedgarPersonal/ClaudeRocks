/**
 * My Rocks Page
 *
 * DECISION: This is the full CRUD page for managing rocks. It differs
 * from the Dashboard in that:
 * 1. Every rock card has edit and delete buttons
 * 2. A dedicated create/edit modal handles both operations
 * 3. Delete requires confirmation to prevent accidents
 *
 * DECISION: We use a single modal for both create and edit. The
 * editingRock state determines which mode the form operates in.
 * This avoids duplicating the form component.
 *
 * DECISION: The delete confirmation uses a separate modal rather than
 * window.confirm() for a consistent, branded experience.
 */
import { useEffect, useState } from 'react'
import { Target } from 'lucide-react'
import useRockStore from '../stores/rockStore'
import { MAX_ROCKS } from '../lib/constants'
import { formatDate } from '../lib/formatters'
import LoadingSpinner from '../components/ui/LoadingSpinner'
import Modal from '../components/ui/Modal'
import Button from '../components/ui/Button'
import RockCard from '../components/rocks/RockCard'
import RockSlot from '../components/rocks/RockSlot'
import RockForm from '../components/rocks/RockForm'

export default function MyRocksPage() {
  const { rocks, isLoading, fetchRocks, createRock, updateRock, deleteRock } =
    useRockStore()

  // Modal states
  const [showFormModal, setShowFormModal] = useState(false)
  const [editingRock, setEditingRock] = useState(null) // null = create mode, object = edit mode
  const [selectedSlot, setSelectedSlot] = useState(null)
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false)
  const [deletingRock, setDeletingRock] = useState(null)
  const [isDeleting, setIsDeleting] = useState(false)

  useEffect(() => {
    fetchRocks()
  }, [fetchRocks])

  // Build slot array
  const slots = [1, 2, 3].map((num) => ({
    number: num,
    rock: rocks.find((r) => r.rock_number === num) || null,
  }))

  const existingNumbers = rocks.map((r) => r.rock_number)

  // --- Handlers ---

  const handleSlotClick = (slotNumber) => {
    setEditingRock(null) // create mode
    setSelectedSlot(slotNumber)
    setShowFormModal(true)
  }

  const handleEdit = (rock) => {
    setEditingRock(rock)
    setSelectedSlot(null) // don't lock the slot when editing
    setShowFormModal(true)
  }

  const handleDeleteClick = (rock) => {
    setDeletingRock(rock)
    setShowDeleteConfirm(true)
  }

  const handleFormSubmit = async (data) => {
    let success
    if (editingRock) {
      success = await updateRock(editingRock.id, data)
    } else {
      success = await createRock(data)
    }

    if (success) {
      setShowFormModal(false)
      setEditingRock(null)
      setSelectedSlot(null)
    }
    return success
  }

  const handleDeleteConfirm = async () => {
    if (!deletingRock) return
    setIsDeleting(true)
    await deleteRock(deletingRock.id)
    setIsDeleting(false)
    setShowDeleteConfirm(false)
    setDeletingRock(null)
  }

  const closeFormModal = () => {
    setShowFormModal(false)
    setEditingRock(null)
    setSelectedSlot(null)
  }

  const closeDeleteModal = () => {
    setShowDeleteConfirm(false)
    setDeletingRock(null)
  }

  const today = formatDate(new Date().toISOString())

  if (isLoading) {
    return <LoadingSpinner text="Loading your rocks..." />
  }

  return (
    <div className="animate-fade-in-up">
      {/* Page header */}
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
            My Rocks
          </h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            {today} — {rocks.length}/{MAX_ROCKS} rocks set
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Target size={20} className="text-primary dark:text-primary-light" />
          <span className="text-sm font-medium text-slate-600 dark:text-slate-400">
            {rocks.length}/{MAX_ROCKS}
          </span>
        </div>
      </div>

      {/* Rock slots */}
      <div className="space-y-4">
        {slots.map(({ number, rock }) =>
          rock ? (
            <RockCard
              key={rock.id}
              rock={rock}
              showActions
              onEdit={handleEdit}
              onDelete={handleDeleteClick}
            />
          ) : (
            <RockSlot
              key={`slot-${number}`}
              number={number}
              onClick={() => handleSlotClick(number)}
            />
          )
        )}
      </div>

      {/* Create / Edit Modal */}
      <Modal
        isOpen={showFormModal}
        onClose={closeFormModal}
        title={editingRock ? 'Edit Rock' : selectedSlot ? `Add Rock #${selectedSlot}` : 'Add a Rock'}
      >
        <RockForm
          initialData={editingRock}
          lockedSlot={selectedSlot}
          existingNumbers={existingNumbers}
          onSubmit={handleFormSubmit}
          onCancel={closeFormModal}
        />
      </Modal>

      {/* Delete Confirmation Modal */}
      <Modal
        isOpen={showDeleteConfirm}
        onClose={closeDeleteModal}
        title="Delete Rock"
      >
        <div className="space-y-4">
          <p className="text-sm text-slate-600 dark:text-slate-400">
            Are you sure you want to delete{' '}
            <span className="font-semibold text-slate-900 dark:text-white">
              "{deletingRock?.title}"
            </span>
            ? This action cannot be undone.
          </p>
          <div className="flex items-center justify-end gap-3">
            <Button variant="ghost" onClick={closeDeleteModal}>
              Cancel
            </Button>
            <Button
              variant="danger"
              onClick={handleDeleteConfirm}
              disabled={isDeleting}
            >
              {isDeleting ? 'Deleting...' : 'Delete Rock'}
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  )
}
