/**
 * Empty Rock Slot Placeholder
 *
 * DECISION: When a rock slot (1, 2, or 3) is unfilled, we show a
 * dashed-border placeholder that invites the user to add a rock.
 * This is better than just showing nothing because:
 * 1. It makes the 3-slot structure visible at all times
 * 2. It serves as a call-to-action ("+ Add Rock #N")
 * 3. It reduces cognitive load — the user sees exactly where they can act
 *
 * DECISION: The slot is clickable and calls onClick, which typically
 * opens the RockForm modal with the slot number pre-selected.
 */
import { Plus } from 'lucide-react'
import clsx from 'clsx'

/**
 * Border colors for empty slots, matching the filled card colors.
 */
const slotBorderColors = {
  1: 'border-blue-300 hover:border-blue-400 dark:border-blue-700 dark:hover:border-blue-500',
  2: 'border-teal-300 hover:border-teal-400 dark:border-teal-700 dark:hover:border-teal-500',
  3: 'border-amber-300 hover:border-amber-400 dark:border-amber-700 dark:hover:border-amber-500',
}

const slotTextColors = {
  1: 'text-blue-400 dark:text-blue-500',
  2: 'text-teal-400 dark:text-teal-500',
  3: 'text-amber-400 dark:text-amber-500',
}

export default function RockSlot({ number, onClick }) {
  return (
    <button
      onClick={onClick}
      className={clsx(
        'w-full rounded-xl border-2 border-dashed p-6',
        'flex flex-col items-center justify-center gap-2',
        'transition-all duration-200 cursor-pointer',
        'hover:bg-slate-50 dark:hover:bg-slate-800/50',
        'focus:outline-none focus:ring-2 focus:ring-primary/50',
        'min-h-[120px]',
        slotBorderColors[number] || slotBorderColors[1]
      )}
      aria-label={`Add Rock #${number}`}
    >
      <div
        className={clsx(
          'rounded-full bg-slate-100 p-2 dark:bg-slate-700',
          slotTextColors[number] || slotTextColors[1]
        )}
      >
        <Plus size={20} />
      </div>
      <span
        className={clsx(
          'text-sm font-medium',
          slotTextColors[number] || slotTextColors[1]
        )}
      >
        Add Rock #{number}
      </span>
    </button>
  )
}
