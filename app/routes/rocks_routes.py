# =============================================================================
# Big Rocks Routes
# =============================================================================
#
# DECISION: CRUD Operations for Big Rocks
# This module handles Create, Read, Update, and Delete operations for
# Big Rocks — the core feature of the application.
#
# BUSINESS RULES:
# 1. Each user can have at most 3 Big Rocks per day
# 2. Rocks can be public (visible to organization) or private
# 3. Every mutation is audit-logged
# 4. Creating/updating a public rock triggers similarity matching
#    and notifications
#
# ROUTE STRUCTURE:
# - GET  /dashboard         → Dashboard with today's rocks
# - GET  /my-rocks          → Manage today's Big Rocks
# - POST /api/rocks         → Create a new Big Rock
# - PUT  /api/rocks/{id}    → Update a Big Rock
# - DELETE /api/rocks/{id}  → Delete a Big Rock
# - GET  /explore           → Browse organization's public rocks
# =============================================================================

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Request, Form, status
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func

from app.database import get_db
from app.models import BigRock, User, Visibility, Notification
from app.auth import get_current_user
from app.services.audit_service import log_audit, rock_to_dict
from app.services.notification_service import check_and_notify_matches
from app.services.matching_service import find_similar_rocks

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


# =============================================================================
# HTML Page Routes
# =============================================================================

@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(
    request: Request,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Dashboard showing today's Big Rocks and recent notifications.

    DECISION: Dashboard as the Home Page
    After login, users land on the dashboard which shows:
    1. Their 3 Big Rocks for today (or prompts to create them)
    2. Unread notification count
    3. Quick links to explore and manage rocks

    ALTERNATIVE: Separate landing page with organization overview.
    Simpler to go straight to the user's rocks — it's the primary action.
    """
    today = date.today()

    # Fetch today's rocks for the current user
    result = await db.execute(
        select(BigRock).where(
            and_(BigRock.user_id == user.id, BigRock.rock_date == today)
        ).order_by(BigRock.rock_number)
    )
    rocks = result.scalars().all()

    # Count unread notifications
    notif_result = await db.execute(
        select(func.count(Notification.id)).where(
            and_(Notification.user_id == user.id, Notification.is_read == False)
        )
    )
    unread_count = notif_result.scalar()

    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "user": user,
        "rocks": rocks,
        "today": today,
        "unread_count": unread_count,
    })


@router.get("/my-rocks", response_class=HTMLResponse)
async def my_rocks_page(
    request: Request,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Page for managing today's Big Rocks (create/edit/delete)."""
    today = date.today()
    result = await db.execute(
        select(BigRock).where(
            and_(BigRock.user_id == user.id, BigRock.rock_date == today)
        ).order_by(BigRock.rock_number)
    )
    rocks = result.scalars().all()

    # Count unread notifications for the nav badge
    notif_result = await db.execute(
        select(func.count(Notification.id)).where(
            and_(Notification.user_id == user.id, Notification.is_read == False)
        )
    )
    unread_count = notif_result.scalar()

    return templates.TemplateResponse("my_rocks.html", {
        "request": request,
        "user": user,
        "rocks": rocks,
        "today": today,
        "unread_count": unread_count,
        "max_rocks": 3,
    })


@router.get("/explore", response_class=HTMLResponse)
async def explore_page(
    request: Request,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Explore page showing all public Big Rocks in the organization.

    DECISION: Organization-Scoped Exploration
    Users can only see rocks from their own organization. This provides
    organizational boundary enforcement without complex role-based access.

    FEATURE: Similarity Matching Display
    If the current user has Big Rocks, the explore page highlights which
    of their rocks are similar to others, making collaboration opportunities
    immediately visible.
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

    # Group rocks by user for display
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
                matches[m["id"]] = {
                    "score": m["similarity_score"],
                    "my_rock_title": rock.title,
                }

    # Count unread notifications for nav badge
    notif_result = await db.execute(
        select(func.count(Notification.id)).where(
            and_(Notification.user_id == user.id, Notification.is_read == False)
        )
    )
    unread_count = notif_result.scalar()

    return templates.TemplateResponse("explore.html", {
        "request": request,
        "user": user,
        "users_rocks": users_rocks,
        "matches": matches,
        "today": today,
        "unread_count": unread_count,
    })


# =============================================================================
# API Routes
# =============================================================================

@router.post("/api/rocks")
async def create_rock(
    request: Request,
    title: str = Form(...),
    description: str = Form(""),
    visibility: str = Form("public"),
    rock_number: int = Form(...),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new Big Rock for today.

    BUSINESS RULE: Maximum 3 rocks per day.
    This constraint is the core of the "Big Rocks" concept — forcing
    prioritization by limiting to 3 items. More items would defeat the
    purpose of identifying truly important work.

    DECISION: Application-Level Constraint (not database)
    We check the count in code rather than using a database constraint.
    This provides better error messages and is easier to modify.

    ALTERNATIVE: Database CHECK constraint or trigger. More reliable
    (can't be bypassed by direct SQL) but harder to produce user-friendly
    error messages.
    """
    today = date.today()

    # Check if user already has 3 rocks today
    count_result = await db.execute(
        select(func.count(BigRock.id)).where(
            and_(BigRock.user_id == user.id, BigRock.rock_date == today)
        )
    )
    count = count_result.scalar()
    if count >= 3:
        return JSONResponse(
            status_code=400,
            content={"detail": "Maximum 3 Big Rocks per day. Focus on what matters most!"},
        )

    # Check for duplicate rock_number for today
    existing = await db.execute(
        select(BigRock).where(
            and_(
                BigRock.user_id == user.id,
                BigRock.rock_date == today,
                BigRock.rock_number == rock_number,
            )
        )
    )
    if existing.scalar_one_or_none():
        return JSONResponse(
            status_code=400,
            content={"detail": f"Big Rock #{rock_number} already exists for today."},
        )

    vis = Visibility.PUBLIC if visibility == "public" else Visibility.PRIVATE
    rock = BigRock(
        user_id=user.id,
        title=title,
        description=description,
        rock_date=today,
        visibility=vis,
        rock_number=rock_number,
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

    return RedirectResponse(url="/my-rocks", status_code=302)


@router.post("/api/rocks/{rock_id}/update")
async def update_rock(
    rock_id: int,
    request: Request,
    title: str = Form(...),
    description: str = Form(""),
    visibility: str = Form("public"),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Update an existing Big Rock.

    DECISION: POST for Updates (not PUT)
    HTML forms only support GET and POST methods. To use PUT/DELETE, we'd
    need JavaScript (fetch API). We use POST with a separate URL pattern
    (/api/rocks/{id}/update) for simplicity.

    ALTERNATIVE: Use JavaScript fetch() with PUT method. More RESTful but
    requires JavaScript and doesn't degrade gracefully without it.

    The audit log captures both the old and new values, creating a complete
    change history for every modification.
    """
    # Fetch the existing rock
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

    # Update the rock
    rock.title = title
    rock.description = description
    rock.visibility = Visibility.PUBLIC if visibility == "public" else Visibility.PRIVATE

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

    # Re-check for similar rocks (content may have changed)
    await check_and_notify_matches(db, user, rock)

    return RedirectResponse(url="/my-rocks", status_code=302)


@router.post("/api/rocks/{rock_id}/delete")
async def delete_rock(
    rock_id: int,
    request: Request,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Delete a Big Rock.

    DECISION: Hard Delete with Audit Log
    We physically delete the rock from the database but preserve a record
    in the audit log with the old values.

    ALTERNATIVE: Soft Delete
    Add an is_deleted flag and filter it out of queries. Advantages:
    - Data is never lost
    - Can "undo" deletes
    - Referential integrity maintained (notifications can still reference it)
    Disadvantages:
    - Every query needs WHERE is_deleted = false
    - Database grows indefinitely
    - GDPR "right to erasure" requires actual deletion anyway

    For this app, hard delete + audit log gives us history without the
    complexity of soft deletes.
    """
    result = await db.execute(
        select(BigRock).where(
            and_(BigRock.id == rock_id, BigRock.user_id == user.id)
        )
    )
    rock = result.scalar_one_or_none()
    if not rock:
        raise HTTPException(status_code=404, detail="Big Rock not found")

    # Audit the deletion (capture what was deleted)
    await log_audit(
        db=db,
        user_id=user.id,
        entity_type="big_rock",
        entity_id=rock.id,
        action="delete",
        old_value=rock_to_dict(rock),
    )

    await db.delete(rock)
    return RedirectResponse(url="/my-rocks", status_code=302)
