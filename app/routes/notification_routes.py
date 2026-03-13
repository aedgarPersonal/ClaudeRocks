# =============================================================================
# Notification Routes
# =============================================================================
#
# DECISION: Simple Notification Management
# Users can view their notifications and mark them as read. Notifications
# are never deleted — they serve as a historical record of collaboration
# opportunities.
#
# ROUTE STRUCTURE:
# - GET  /notifications              → Notification page (HTML)
# - GET  /api/notifications/count    → Unread count (JSON, for polling)
# - POST /api/notifications/read-all → Mark all as read
# =============================================================================

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, update

from app.database import get_db
from app.models import Notification, User, BigRock
from app.auth import get_current_user

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/notifications", response_class=HTMLResponse)
async def notifications_page(
    request: Request,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Display all notifications for the current user.

    DECISION: Show All Notifications (not just unread)
    We display all notifications with visual distinction for read vs unread.
    This lets users review past collaboration opportunities.

    ALTERNATIVE: Only show unread notifications with a "view history" link.
    Simpler UI but users can't easily find past suggestions.
    """
    result = await db.execute(
        select(Notification)
        .where(Notification.user_id == user.id)
        .order_by(Notification.created_at.desc())
        .limit(50)
    )
    notifications = result.scalars().all()

    # Count unread for nav badge
    unread_result = await db.execute(
        select(func.count(Notification.id)).where(
            and_(Notification.user_id == user.id, Notification.is_read == False)
        )
    )
    unread_count = unread_result.scalar()

    return templates.TemplateResponse("notifications.html", {
        "request": request,
        "user": user,
        "notifications": notifications,
        "unread_count": unread_count,
    })


@router.get("/api/notifications/count")
async def notification_count(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Return the count of unread notifications as JSON.

    DECISION: Polling Endpoint for Real-Time Updates
    The frontend periodically calls this endpoint to check for new
    notifications. The polling interval is set in the JavaScript (30 seconds).

    ALTERNATIVES CONSIDERED:
    - WebSocket: Persistent connection, instant updates. But requires
      WebSocket infrastructure and connection management.
    - Server-Sent Events (SSE): Simpler than WebSocket, one-way stream.
      FastAPI supports SSE via StreamingResponse. Good middle ground.
    - Long polling: Server holds the request until new data is available.
      More efficient than regular polling but more complex.

    Regular polling at 30-second intervals is simple, reliable, and
    sufficient for this use case. The notification count is a lightweight
    query (indexed column, single integer result).
    """
    result = await db.execute(
        select(func.count(Notification.id)).where(
            and_(Notification.user_id == user.id, Notification.is_read == False)
        )
    )
    return JSONResponse({"count": result.scalar()})


@router.post("/api/notifications/read-all")
async def mark_all_read(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Mark all notifications as read for the current user.

    DECISION: Bulk Update (not individual)
    A single SQL UPDATE is far more efficient than updating each notification
    individually. For 100 notifications, this is 1 query vs 100 queries.

    ALTERNATIVE: Individual mark-as-read (POST /api/notifications/{id}/read).
    Useful for UIs where users click individual notifications. We could add
    this later while keeping the bulk endpoint for convenience.
    """
    await db.execute(
        update(Notification)
        .where(and_(Notification.user_id == user.id, Notification.is_read == False))
        .values(is_read=True)
    )
    return RedirectResponse(url="/notifications", status_code=302)
