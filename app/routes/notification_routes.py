# =============================================================================
# Notification Routes — JSON API
# =============================================================================
#
# DECISION: Pure JSON API for Notifications
# Previously returned HTML templates. Now returns JSON for the React SPA.
#
# ROUTE STRUCTURE:
# - GET  /api/notifications       → List all notifications (paginated)
# - GET  /api/notifications/count → Unread count (for navbar badge polling)
# - POST /api/notifications/read-all → Mark all as read
#
# POLLING vs REAL-TIME:
# The SPA polls GET /api/notifications/count every 30 seconds to update
# the notification badge. This is simple and reliable.
#
# ALTERNATIVES for real-time:
# - WebSocket: Persistent bidirectional connection. Best UX but requires
#   connection management and WebSocket-capable infrastructure.
# - Server-Sent Events (SSE): One-way push from server. Simpler than
#   WebSockets, good for notifications. FastAPI supports via StreamingResponse.
# - Long polling: Server holds request until data available. More efficient
#   than regular polling but complex to implement correctly.
# =============================================================================

from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, update

from app.database import get_db
from app.models import Notification, User
from app.auth import get_current_user
from app.schemas import NotificationResponse

router = APIRouter()


@router.get("/api/notifications")
async def list_notifications(
    limit: int = Query(50, ge=1, le=200, description="Max notifications to return"),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    List all notifications for the current user, most recent first.

    DECISION: Simple limit-based pagination (not cursor-based)
    For a notification list that's typically <100 items, a simple LIMIT is
    sufficient. Cursor-based pagination would be better for large datasets.
    """
    result = await db.execute(
        select(Notification)
        .where(Notification.user_id == user.id)
        .order_by(Notification.created_at.desc())
        .limit(limit)
    )
    notifications = result.scalars().all()
    return [NotificationResponse.model_validate(n) for n in notifications]


@router.get("/api/notifications/count")
async def notification_count(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Return the count of unread notifications as JSON.
    Called by the frontend every 30 seconds for the navbar badge.
    """
    result = await db.execute(
        select(func.count(Notification.id)).where(
            and_(Notification.user_id == user.id, Notification.is_read == False)
        )
    )
    return {"count": result.scalar()}


@router.post("/api/notifications/read-all")
async def mark_all_read(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Mark all notifications as read for the current user.

    DECISION: Return JSON (not redirect)
    Previously returned RedirectResponse to /notifications. Now returns
    JSON confirmation so the SPA can update its state without a page reload.
    """
    await db.execute(
        update(Notification)
        .where(and_(Notification.user_id == user.id, Notification.is_read == False))
        .values(is_read=True)
    )
    return {"message": "All notifications marked as read"}
