/**
 * Accessible Modal Dialog
 *
 * DECISION: We use a portal-free approach (just a fixed overlay) because
 * the modal always renders at the top of the visual stack via z-50.
 *
 * DECISION: Accessibility features:
 * 1. role="dialog" and aria-modal for screen readers
 * 2. Escape key closes the modal
 * 3. Clicking the backdrop closes the modal
 * 4. Focus trap is not implemented here for simplicity, but could be
 *    added with a library like focus-trap-react if needed.
 *
 * DECISION: Animations use Tailwind's transition utilities for a smooth
 * fade-in/scale effect that feels polished.
 */
import { useEffect, useCallback } from 'react'
import { X } from 'lucide-react'
import clsx from 'clsx'

export default function Modal({ isOpen, onClose, title, children, className }) {
  /**
   * Handle Escape key press to close the modal.
   * useCallback prevents re-creating the handler on every render.
   */
  const handleKeyDown = useCallback(
    (e) => {
      if (e.key === 'Escape') onClose()
    },
    [onClose]
  )

  useEffect(() => {
    if (isOpen) {
      // Listen for Escape key when modal is open
      document.addEventListener('keydown', handleKeyDown)
      // Prevent body scroll while modal is open
      document.body.style.overflow = 'hidden'
    }

    return () => {
      document.removeEventListener('keydown', handleKeyDown)
      document.body.style.overflow = ''
    }
  }, [isOpen, handleKeyDown])

  // Don't render anything when closed
  if (!isOpen) return null

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center p-4"
      role="dialog"
      aria-modal="true"
      aria-label={title}
    >
      {/* Backdrop — clicking it closes the modal */}
      <div
        className="absolute inset-0 bg-black/50 backdrop-blur-sm animate-fade-in-up"
        onClick={onClose}
        aria-hidden="true"
      />

      {/* Modal content panel */}
      <div
        className={clsx(
          'relative w-full max-w-lg rounded-2xl bg-white p-6 shadow-2xl',
          'dark:bg-slate-800',
          'animate-fade-in-up',
          className
        )}
      >
        {/* Header with title and close button */}
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-lg font-semibold text-slate-900 dark:text-white">
            {title}
          </h2>
          <button
            onClick={onClose}
            className="rounded-lg p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-600 dark:hover:bg-slate-700 dark:hover:text-slate-300 transition-colors"
            aria-label="Close dialog"
          >
            <X size={20} />
          </button>
        </div>

        {/* Modal body — the caller provides the content */}
        {children}
      </div>
    </div>
  )
}
