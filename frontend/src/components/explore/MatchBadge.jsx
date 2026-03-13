/**
 * Match Badge Component
 *
 * DECISION: This badge shows how similar another user's rock is to
 * one of your own. The color coding provides instant visual feedback:
 * - Green (>=30%): strong alignment — worth discussing
 * - Amber (15-29%): moderate alignment — worth knowing about
 * - Below 15%: not shown (the explore endpoint only returns meaningful matches)
 *
 * DECISION: We show "matches your: [rock title]" to give context about
 * which of YOUR rocks aligns with this person's rock.
 */
import clsx from 'clsx'
import { formatScore } from '../../lib/formatters'

export default function MatchBadge({ score, matchedRockTitle }) {
  if (score == null || score < 0.15) return null

  const isStrong = score >= 0.3

  return (
    <div
      className={clsx(
        'inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1 text-xs',
        isStrong
          ? 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-300'
          : 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-300'
      )}
    >
      <span className="font-semibold">{formatScore(score)}</span>
      {matchedRockTitle && (
        <span className="text-xs opacity-80">
          matches your: {matchedRockTitle}
        </span>
      )}
    </div>
  )
}
