# =============================================================================
# Big Rocks Routes — JSON API
# =============================================================================
#
# DECISION: RESTful JSON API (SPA Migration)
# Previously, these routes used Form() parameters and returned HTML templates
# or RedirectResponses. Now they follow REST conventions:
#
# - GET    /api/rocks         → List today's rocks (or by date)
# - POST   /api/rocks         → Create a new rock (JSON body)
# - PUT    /api/rocks/{id}    → Update a rock (JSON body)
# - DELETE /api/rocks/{id}    → Delete a rock
# - GET    /api/explore       → Organization-wide public rocks with match data
#
# DECISION: REST Verbs (PUT/DELETE) Instead of POST-with-URL-pattern
# HTML forms only support GET/POST, which is why the old Jinja2 app used
# POST /api/rocks/{id}/update and POST /api/rocks/{id}/delete.
# The React SPA uses fetch() which supports all HTTP methods, so we can
# use proper REST semantics: PUT for updates, DELETE for removals.
#
# BUSINESS RULES:
# 1. Max 3 Big Rocks per user per day
# 2. Public rocks visible to organization via /api/explore
# 3. Every mutation is audit-logged
# 4. Creating/updating a public rock triggers similarity matching
# =============================================================================

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func

from app.database import get_db
from app.models import BigRock, User, Visibility, Notification
from app.auth import get_current_user
from app.services.audit_service import log_audit, rock_to_dict
from app.services.notification_service import check_and_notify_matches
from app.services.matching_service import find_similar_rocks
from app.schemas import RockCreate, RockUpdate, RockResponse, UserResponse, ExploreUserResponse

router = APIRouter()


# =============================================================================
# API Routes
# =============================================================================

@router.get("/api/rocks")
async def list_rocks(
    rock_date: Optional[str] = Query(None, description="Date filter (YYYY-MM-DD). Defaults to today."),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    List the current user's Big Rocks for a given date.

    DECISION: Default to Today
    If no date is provided, returns today's rocks. This matches the typical
    use case — executives plan their current day's priorities.

    DECISION: Return Array (not paginated)
    Max 3 rocks per day means pagination is unnecessary. A simple array
    response keeps the API clean and the frontend simple.
    """
    target_date = date.fromisoformat(rock_date) if rock_date else date.today()

    result = await db.execute(
        select(BigRock).where(
            and_(BigRock.user_id == user.id, BigRock.rock_date == target_date)
        ).order_by(BigRock.rock_number)
    )
    rocks = result.scalars().all()
    return [RockResponse.model_validate(r) for r in rocks]


@router.post("/api/rocks", status_code=status.HTTP_201_CREATED)
async def create_rock(
    data: RockCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new Big Rock for today.

    BUSINESS RULE: Maximum 3 rocks per day.
    This constraint is the core of the "Big Rocks" concept — forcing
    prioritization by limiting to 3 items.
    """
    today = date.today()

    # Check if user already has 3 rocks today
    count_result = await db.execute(
        select(func.count(BigRock.id)).where(
            and_(BigRock.user_id == user.id, BigRock.rock_date == today)
        )
    )
    if count_result.scalar() >= 3:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum 3 Big Rocks per day. Focus on what matters most!",
        )

    # Check for duplicate rock_number
    existing = await db.execute(
        select(BigRock).where(
            and_(
                BigRock.user_id == user.id,
                BigRock.rock_date == today,
                BigRock.rock_number == data.rock_number,
            )
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Big Rock #{data.rock_number} already exists for today.",
        )

    vis = Visibility.PUBLIC if data.visibility == "public" else Visibility.PRIVATE
    rock = BigRock(
        user_id=user.id,
        title=data.title,
        description=data.description,
        rock_date=today,
        visibility=vis,
        rock_number=data.rock_number,
    )
    db.add(rock)
    await db.flush()

    # Audit the creation
    await log_audit(
        db=db,
        user_id=user.id,
        entity_type="big_rock",
        entity_id=rock.id,
        action="create",
        new_value=rock_to_dict(rock),
    )

    # Check for similar rocks and create notifications
    await check_and_notify_matches(db, user, rock)

    return RockResponse.model_validate(rock)


@router.put("/api/rocks/{rock_id}")
async def update_rock(
    rock_id: int,
    data: RockUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Update an existing Big Rock.

    DECISION: Partial Updates (PATCH-style on PUT)
    Only provided fields are updated. This lets the frontend send just the
    fields that changed (e.g., toggling visibility without resending title).

    ALTERNATIVE: Require all fields (true PUT semantics). More strict but
    forces the frontend to always send the complete object. PATCH would be
    the "correct" HTTP method for partial updates, but PUT is more commonly
    used in practice for simplicity.
    """
    result = await db.execute(
        select(BigRock).where(
            and_(BigRock.id == rock_id, BigRock.user_id == user.id)
        )
    )
    rock = result.scalar_one_or_none()
    if not rock:
        raise HTTPException(status_code=404, detail="Big Rock not found")

    # Capture old values for audit
    old_values = rock_to_dict(rock)

    # Apply updates (only non-None fields)
    if data.title is not None:
        rock.title = data.title
    if data.description is not None:
        rock.description = data.description
    if data.visibility is not None:
        rock.visibility = Visibility.PUBLIC if data.visibility == "public" else Visibility.PRIVATE

    # Audit the update
    await log_audit(
        db=db,
        user_id=user.id,
        entity_type="big_rock",
        entity_id=rock.id,
        action="update",
        old_value=old_values,
        new_value=rock_to_dict(rock),
    )

    # Re-check for similar rocks
    await check_and_notify_matches(db, user, rock)

    return RockResponse.model_validate(rock)


@router.delete("/api/rocks/{rock_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_rock(
    rock_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Delete a Big Rock.

    DECISION: Hard Delete with Audit Log
    The rock is physically deleted, but the audit log preserves what existed.
    Returns 204 No Content (REST convention for successful deletes).
    """
    result = await db.execute(
        select(BigRock).where(
            and_(BigRock.id == rock_id, BigRock.user_id == user.id)
        )
    )
    rock = result.scalar_one_or_none()
    if not rock:
        raise HTTPException(status_code=404, detail="Big Rock not found")

    await log_audit(
        db=db,
        user_id=user.id,
        entity_type="big_rock",
        entity_id=rock.id,
        action="delete",
        old_value=rock_to_dict(rock),
    )

    await db.delete(rock)
    return None


@router.get("/api/explore")
async def explore(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get all public Big Rocks in the user's organization for today,
    grouped by user, with similarity match data.

    DECISION: Pre-computed Match Data in Response
    Rather than making the frontend call a separate matching API, we compute
    similarity scores server-side and include them in the response. This keeps
    the TF-IDF logic on the backend (where scikit-learn is available) and
    reduces the number of API calls.

    RESPONSE STRUCTURE:
    [
        {
            "user": {id, email, full_name, ...},
            "rocks": [{id, title, description, ...}, ...],
            "matches": {rock_id: {score: 0.45, my_rock_title: "..."}}
        },
        ...
    ]
    """
    today = date.today()

    # Get the current user's rocks for matching
    my_rocks_result = await db.execute(
        select(BigRock).where(
            and_(BigRock.user_id == user.id, BigRock.rock_date == today)
        ).order_by(BigRock.rock_number)
    )
    my_rocks = my_rocks_result.scalars().all()

    # Get all public rocks from the organization (excluding current user)
    org_rocks_result = await db.execute(
        select(BigRock, User).join(User).where(
            and_(
                BigRock.user_id != user.id,
                BigRock.visibility == Visibility.PUBLIC,
                BigRock.rock_date == today,
                User.organization == user.organization,
            )
        ).order_by(User.full_name, BigRock.rock_number)
    )
    org_rocks = org_rocks_result.all()

    # Group rocks by user
    users_rocks = {}
    for row in org_rocks:
        uid = row.User.id
        if uid not in users_rocks:
            users_rocks[uid] = {
                "user": row.User,
                "rocks": [],
            }
        users_rocks[uid]["rocks"].append(row.BigRock)

    # Find matches between current user's rocks and org rocks
    matches = {}
    if my_rocks and org_rocks:
        candidates = [
            {
                "id": r.BigRock.id,
                "text": f"{r.BigRock.title} {r.BigRock.description or ''}",
                "title": r.BigRock.title,
                "user_name": r.User.full_name,
                "user_id": r.User.id,
                "rock_date": str(r.BigRock.rock_date),
            }
            for r in org_rocks
        ]
        for rock in my_rocks:
            target_text = f"{rock.title} {rock.description or ''}"
            rock_matches = find_similar_rocks(target_text, candidates)
            for m in rock_matches:
                matches[str(m["id"])] = {
                    "score": m["similarity_score"],
                    "my_rock_title": rock.title,
                }

    # Build response
    result = []
    for uid, data in users_rocks.items():
        user_matches = {}
        for rock in data["rocks"]:
            rock_id_str = str(rock.id)
            if rock_id_str in matches:
                user_matches[rock_id_str] = matches[rock_id_str]

        result.append(ExploreUserResponse(
            user=UserResponse.model_validate(data["user"]),
            rocks=[RockResponse.model_validate(r) for r in data["rocks"]],
            matches=user_matches,
        ))

    return result
