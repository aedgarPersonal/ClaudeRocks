/**
 * User Rocks Card (Explore Page)
 *
 * DECISION: This card shows a single user's public rocks along with
 * any match badges. It's the primary UI element on the Explore page.
 *
 * DECISION: We show the user's full name and organization for context,
 * since the Explore page shows rocks from across the entire organization.
 *
 * DECISION: Each rock within the card can have a MatchBadge if the
 * explore API returned a match score for that rock relative to the
 * current user's rocks.
 */
import { Target } from 'lucide-react'
import Card from '../ui/Card'
import MatchBadge from './MatchBadge'

export default function UserRocksCard({ userData }) {
  const { user, rocks, matches } = userData

  return (
    <Card className="animate-fade-in-up">
      {/* User info header */}
      <div className="mb-4 flex items-center gap-3">
        {/* Avatar placeholder — first letter of name */}
        <div className="flex h-10 w-10 items-center justify-center rounded-full bg-primary/10 text-primary font-semibold dark:bg-primary-light/10 dark:text-primary-light">
          {user.full_name?.charAt(0)?.toUpperCase() || '?'}
        </div>
        <div>
          <h3 className="text-sm font-semibold text-slate-900 dark:text-white">
            {user.full_name}
          </h3>
          {user.organization && (
            <p className="text-xs text-slate-500 dark:text-slate-400">
              {user.organization}
            </p>
          )}
        </div>
      </div>

      {/* List of rocks */}
      <div className="space-y-3">
        {rocks.map((rock) => {
          /**
           * Find any match data for this rock.
           * The matches array (from the API) contains objects with
           * rock_id, score, and matched_rock_title fields.
           */
          const match = matches?.find((m) => m.rock_id === rock.id)

          return (
            <div
              key={rock.id}
              className="rounded-lg border border-slate-100 p-3 dark:border-slate-700"
            >
              <div className="flex items-start gap-2">
                <Target
                  size={16}
                  className="mt-0.5 flex-shrink-0 text-slate-400"
                />
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-slate-800 dark:text-slate-200">
                    {rock.title}
                  </p>
                  {rock.description && (
                    <p className="mt-0.5 text-xs text-slate-500 dark:text-slate-400 line-clamp-2">
                      {rock.description}
                    </p>
                  )}

                  {/* Match badge if this rock aligns with one of yours */}
                  {match && (
                    <div className="mt-2">
                      <MatchBadge
                        score={match.score}
                        matchedRockTitle={match.matched_rock_title}
                      />
                    </div>
                  )}
                </div>
              </div>
            </div>
          )
        })}
      </div>
    </Card>
  )
}
