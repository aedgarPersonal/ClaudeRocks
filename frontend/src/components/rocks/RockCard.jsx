/**
 * Rock Card Component
 *
 * DECISION: Each rock gets a colored left border based on its rock_number
 * (1=blue, 2=teal, 3=amber). This visual cue helps users quickly
 * distinguish their priority ordering at a glance.
 *
 * DECISION: Edit and delete buttons are optional (via showActions prop)
 * because RockCard is used in multiple contexts:
 * - MyRocks page: shows edit/delete
 * - Dashboard: may show edit/delete
 * - Explore page: no actions (other users' rocks)
 */
import { Pencil, Trash2, Eye, EyeOff } from 'lucide-react'
import clsx from 'clsx'
import Card from '../ui/Card'

/**
 * Left border color per rock number.
 * These colors match the app's professional palette.
 */
const borderColors = {
  1: 'border-l-blue-500',
  2: 'border-l-teal-500',
  3: 'border-l-amber-500',
}

/**
 * Rock number label badges.
 */
const rockLabels = {
  1: { text: 'Rock #1', bg: 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-300' },
  2: { text: 'Rock #2', bg: 'bg-teal-100 text-teal-700 dark:bg-teal-900/30 dark:text-teal-300' },
  3: { text: 'Rock #3', bg: 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-300' },
}

export default function RockCard({ rock, showActions = false, onEdit, onDelete }) {
  const label = rockLabels[rock.rock_number] || rockLabels[1]

  return (
    <Card
      className={clsx(
        'border-l-4 animate-fade-in-up',
        borderColors[rock.rock_number] || 'border-l-blue-500'
      )}
    >
      {/* Header: rock number badge + visibility indicator + actions */}
      <div className="mb-3 flex items-start justify-between">
        <div className="flex items-center gap-2">
          {/* Rock number badge */}
          <span
            className={clsx(
              'inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium',
              label.bg
            )}
          >
            {label.text}
          </span>

          {/* Visibility indicator */}
          <span
            className={clsx(
              'inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs',
              rock.visibility === 'public'
                ? 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-300'
                : 'bg-slate-100 text-slate-500 dark:bg-slate-700 dark:text-slate-400'
            )}
          >
            {rock.visibility === 'public' ? (
              <Eye size={12} />
            ) : (
              <EyeOff size={12} />
            )}
            {rock.visibility === 'public' ? 'Public' : 'Private'}
          </span>
        </div>

        {/* Edit / Delete buttons (only shown on MyRocks page) */}
        {showActions && (
          <div className="flex items-center gap-1">
            <button
              onClick={() => onEdit?.(rock)}
              className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-100 hover:text-primary dark:hover:bg-slate-700 dark:hover:text-primary-light transition-colors"
              aria-label={`Edit ${rock.title}`}
            >
              <Pencil size={16} />
            </button>
            <button
              onClick={() => onDelete?.(rock)}
              className="rounded-lg p-1.5 text-slate-400 hover:bg-red-50 hover:text-red-600 dark:hover:bg-red-900/20 dark:hover:text-red-400 transition-colors"
              aria-label={`Delete ${rock.title}`}
            >
              <Trash2 size={16} />
            </button>
          </div>
        )}
      </div>

      {/* Rock title */}
      <h3 className="mb-1 text-base font-semibold text-slate-900 dark:text-white">
        {rock.title}
      </h3>

      {/* Rock description (optional) */}
      {rock.description && (
        <p className="text-sm leading-relaxed text-slate-500 dark:text-slate-400">
          {rock.description}
        </p>
      )}
    </Card>
  )
}
