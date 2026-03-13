/**
 * Rock Create/Edit Form
 *
 * DECISION: This form handles both creating and editing rocks. When an
 * initialData prop is provided, the form pre-fills with existing values
 * (edit mode). Otherwise, it starts empty (create mode).
 *
 * DECISION: We use controlled inputs (value + onChange) for form state
 * because it gives us full control over validation and submission.
 * React's useState is sufficient — no need for a form library.
 *
 * DECISION: The visibility field uses a toggle switch (checkbox styled
 * as a switch) because it's a binary choice that benefits from a visual
 * on/off metaphor, which is more intuitive than a dropdown.
 *
 * DECISION: rock_number is a select with options 1, 2, 3. When used
 * from a specific slot (e.g., clicking "Add Rock #2"), the slot number
 * is pre-selected and the select is disabled.
 */
import { useState } from 'react'
import { MAX_ROCKS } from '../../lib/constants'
import Button from '../ui/Button'

export default function RockForm({
  initialData = null,
  lockedSlot = null,
  existingNumbers = [],
  onSubmit,
  onCancel,
}) {
  // Form state — pre-fill from initialData if editing
  const [title, setTitle] = useState(initialData?.title || '')
  const [description, setDescription] = useState(initialData?.description || '')
  const [visibility, setVisibility] = useState(initialData?.visibility || 'public')
  const [rockNumber, setRockNumber] = useState(
    lockedSlot || initialData?.rock_number || 1
  )
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [errors, setErrors] = useState({})

  /** Validate the form and return true if valid. */
  const validate = () => {
    const newErrors = {}

    if (!title.trim()) {
      newErrors.title = 'Title is required'
    } else if (title.trim().length > 200) {
      newErrors.title = 'Title must be 200 characters or less'
    }

    if (description.length > 1000) {
      newErrors.description = 'Description must be 1000 characters or less'
    }

    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  const handleSubmit = async (e) => {
    e.preventDefault()

    if (!validate()) return

    setIsSubmitting(true)

    const data = {
      title: title.trim(),
      description: description.trim(),
      visibility,
      rock_number: Number(rockNumber),
    }

    const success = await onSubmit(data)
    setIsSubmitting(false)

    // If submission failed, keep the form open so the user can fix issues
    // (onSubmit returns true/false from the store action)
  }

  /**
   * Determine which slot numbers are available for selection.
   * If editing, the current rock's number is always available.
   * Numbers already used by other rocks are disabled.
   */
  const getAvailableNumbers = () => {
    return [1, 2, 3].map((num) => ({
      value: num,
      label: `Rock #${num}`,
      disabled:
        existingNumbers.includes(num) &&
        num !== initialData?.rock_number,
    }))
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {/* Title field */}
      <div>
        <label
          htmlFor="rock-title"
          className="mb-1 block text-sm font-medium text-slate-700 dark:text-slate-300"
        >
          Title <span className="text-red-500">*</span>
        </label>
        <input
          id="rock-title"
          type="text"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="What's your Big Rock?"
          className={`w-full rounded-lg border px-3 py-2 text-sm transition-colors
            focus:outline-none focus:ring-2 focus:ring-primary/50
            dark:bg-slate-700 dark:text-white dark:border-slate-600
            ${errors.title ? 'border-red-300 focus:ring-red-500/50' : 'border-slate-300'}`}
          autoFocus
        />
        {errors.title && (
          <p className="mt-1 text-xs text-red-500">{errors.title}</p>
        )}
      </div>

      {/* Description field */}
      <div>
        <label
          htmlFor="rock-description"
          className="mb-1 block text-sm font-medium text-slate-700 dark:text-slate-300"
        >
          Description
        </label>
        <textarea
          id="rock-description"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder="Why is this important? (optional)"
          rows={3}
          className={`w-full rounded-lg border px-3 py-2 text-sm transition-colors resize-none
            focus:outline-none focus:ring-2 focus:ring-primary/50
            dark:bg-slate-700 dark:text-white dark:border-slate-600
            ${errors.description ? 'border-red-300 focus:ring-red-500/50' : 'border-slate-300'}`}
        />
        {errors.description && (
          <p className="mt-1 text-xs text-red-500">{errors.description}</p>
        )}
      </div>

      {/* Rock Number selector */}
      <div>
        <label
          htmlFor="rock-number"
          className="mb-1 block text-sm font-medium text-slate-700 dark:text-slate-300"
        >
          Priority Slot
        </label>
        <select
          id="rock-number"
          value={rockNumber}
          onChange={(e) => setRockNumber(Number(e.target.value))}
          disabled={lockedSlot !== null}
          className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm transition-colors
            focus:outline-none focus:ring-2 focus:ring-primary/50
            dark:bg-slate-700 dark:text-white dark:border-slate-600
            disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {getAvailableNumbers().map(({ value, label, disabled }) => (
            <option key={value} value={value} disabled={disabled}>
              {label} {disabled ? '(taken)' : ''}
            </option>
          ))}
        </select>
      </div>

      {/* Visibility toggle switch */}
      <div className="flex items-center justify-between">
        <div>
          <label className="text-sm font-medium text-slate-700 dark:text-slate-300">
            Visibility
          </label>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            {visibility === 'public'
              ? 'Visible to your organization'
              : 'Only visible to you'}
          </p>
        </div>

        {/* Custom toggle switch */}
        <button
          type="button"
          role="switch"
          aria-checked={visibility === 'public'}
          onClick={() =>
            setVisibility(visibility === 'public' ? 'private' : 'public')
          }
          className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors duration-200
            ${visibility === 'public' ? 'bg-primary' : 'bg-slate-300 dark:bg-slate-600'}`}
        >
          <span
            className={`inline-block h-4 w-4 rounded-full bg-white transition-transform duration-200
              ${visibility === 'public' ? 'translate-x-6' : 'translate-x-1'}`}
          />
        </button>
      </div>

      {/* Form actions */}
      <div className="flex items-center justify-end gap-3 pt-2">
        <Button type="button" variant="ghost" onClick={onCancel}>
          Cancel
        </Button>
        <Button type="submit" disabled={isSubmitting}>
          {isSubmitting
            ? 'Saving...'
            : initialData
            ? 'Update Rock'
            : 'Create Rock'}
        </Button>
      </div>
    </form>
  )
}
