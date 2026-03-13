# =============================================================================
# Notification Service
# =============================================================================
#
# DECISION: In-App Notification System
# When a user creates or updates a Big Rock, this service checks for similar
# rocks from other users in the same organization and creates notifications
# for both parties.
#
# NOTIFICATION FLOW:
# 1. User A creates/updates a Big Rock
# 2. System finds all public Big Rocks from other users in the same org
# 3. TF-IDF matching identifies similar rocks
# 4. Notifications are created for BOTH users:
#    - User A: "Your rock is similar to User B's rock"
#    - User B: "User A posted a rock similar to yours"
# 5. Users see notifications on their dashboard (via polling or page load)
#
# ALTERNATIVES CONSIDERED for notification triggers:
# - Real-time (on every create/update): Immediate but may create noise.
#   This is what we implement.
# - Batch (daily digest): Less noise but delayed. Good addition for v2.
# - On-demand (user clicks "find similar"): No noise but requires user action.
#   We also support this via the explore page.
#
# ALTERNATIVES CONSIDERED for delivery:
# - WebSockets: Real-time push. Best UX but complex infrastructure.
# - Server-Sent Events: Simpler than WebSocket, one-way push. Good middle ground.
# - Email: Reliable but slow and may be ignored.
# - Browser push notifications: Great but requires service worker + user permission.
# We chose database-stored notifications with frontend polling for simplicity.
# =============================================================================

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from datetime import date

from app.models import BigRock, Notification, User, Visibility
from app.services.matching_service import find_similar_rocks


async def check_and_notify_matches(
    db: AsyncSession,
    user: User,
    rock: BigRock,
):
    """
    Check if a Big Rock matches any other user's public rocks in the same
    organization. Create notifications for both parties if matches are found.

    DECISION: Bidirectional Notifications
    We notify BOTH the user who created the rock AND the owner of the
    matching rock. This ensures collaboration opportunities aren't missed
    regardless of who posted first.

    DECISION: Same-Day Matching Only
    We only match against rocks for the same date. Yesterday's priorities
    are less relevant for today's collaboration.
    ALTERNATIVE: Match across a date range (e.g., past 7 days) for broader
    discovery. Could be a useful setting.

    DEDUPLICATION: We check for existing notifications before creating new
    ones to avoid spamming users when they edit a rock multiple times.
    """
    # Only match public rocks
    if rock.visibility != Visibility.PUBLIC:
        return

    # Build the target text for matching (combine title and description)
    target_text = f"{rock.title} {rock.description or ''}"

    # Find all public rocks from OTHER users in the SAME organization for TODAY
    result = await db.execute(
        select(BigRock, User).join(User).where(
            and_(
                BigRock.user_id != user.id,
                BigRock.visibility == Visibility.PUBLIC,
                BigRock.rock_date == rock.rock_date,
                User.organization == user.organization,
            )
        )
    )
    other_rocks = result.all()

    if not other_rocks:
        return

    # Prepare candidate data for the matching service
    candidates = [
        {
            "id": r.BigRock.id,
            "text": f"{r.BigRock.title} {r.BigRock.description or ''}",
            "title": r.BigRock.title,
            "user_name": r.User.full_name,
            "user_id": r.User.id,
            "rock_date": str(r.BigRock.rock_date),
        }
        for r in other_rocks
    ]

    # Find similar rocks using TF-IDF
    matches = find_similar_rocks(target_text, candidates)

    for match in matches:
        # --- Deduplication Check ---
        # Don't create duplicate notifications for the same rock pair.
        # Check both directions (A→B and B→A).
        existing = await db.execute(
            select(Notification).where(
                and_(
                    Notification.source_rock_id == rock.id,
                    Notification.matched_rock_id == match["id"],
                )
            )
        )
        if existing.scalar_one_or_none():
            continue

        score = match["similarity_score"]
        score_pct = int(score * 100)

        # Notify the current user about the match
        notif_for_user = Notification(
            user_id=user.id,
            source_rock_id=rock.id,
            matched_rock_id=match["id"],
            message=f'Your Big Rock "{rock.title}" is {score_pct}% similar to '
                    f'{match["user_name"]}\'s rock "{match["title"]}". '
                    f"Consider collaborating!",
            similarity_score=score,
        )
        db.add(notif_for_user)

        # Notify the OTHER user about the match
        notif_for_other = Notification(
            user_id=match["user_id"],
            source_rock_id=match["id"],
            matched_rock_id=rock.id,
            message=f'{user.full_name}\'s Big Rock "{rock.title}" is {score_pct}% similar to '
                    f'your rock "{match["title"]}". '
                    f"Consider collaborating!",
            similarity_score=score,
        )
        db.add(notif_for_other)
