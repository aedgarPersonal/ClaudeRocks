# =============================================================================
# Authentication Routes — JSON API
# =============================================================================
#
# DECISION: Pure JSON API (SPA Migration)
# Previously, these routes returned HTML templates and used Form() parameters.
# Now they accept JSON request bodies and return JSON responses, designed to
# be consumed by a React SPA frontend.
#
# KEY CHANGE: Form() → Pydantic Body()
# FastAPI automatically parses JSON request bodies into Pydantic models.
# This provides better validation, auto-generated API docs, and consistency
# with modern API conventions.
#
# AUTH FLOW (Cookie-based JWT):
# 1. Client sends JSON {email, password} to POST /api/auth/login
# 2. Server validates, creates JWT, sets HTTP-only cookie
# 3. Browser automatically sends cookie on subsequent requests
# 4. Client calls GET /api/auth/me to check if session is valid
#
# ALTERNATIVES CONSIDERED for SPA auth:
# - localStorage + Authorization header: Common for SPAs but vulnerable to
#   XSS attacks (JavaScript can read localStorage). We keep HTTP-only cookies
#   because they're invisible to JavaScript, providing XSS protection.
# - Refresh tokens: Better security (short-lived access + long-lived refresh).
#   Adds complexity. Could be added later.
# =============================================================================

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import User
from app.auth import (
    get_password_hash, verify_password, create_access_token,
    get_current_user, get_optional_user
)
from app.services.audit_service import log_audit
from app.schemas import UserCreate, UserLogin, UserResponse

router = APIRouter()


# =============================================================================
# API Routes
# =============================================================================

@router.post("/api/auth/register")
async def register(
    data: UserCreate,
    db: AsyncSession = Depends(get_db),
):
    """
    Register a new user account.

    DECISION: Return JSON + Set Cookie
    On successful registration, we return the user profile as JSON AND set
    the JWT cookie. The SPA receives the user data to update its state, and
    the cookie is automatically stored by the browser for future requests.

    VALIDATION (handled by Pydantic schema):
    - Email must contain @ and is lowercased/trimmed
    - Password must be at least 6 characters
    - full_name and organization are required
    """
    # Check if email already exists
    result = await db.execute(select(User).where(User.email == data.email))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )

    # Create the user with a hashed password
    user = User(
        email=data.email,
        full_name=data.full_name,
        organization=data.organization,
        password_hash=get_password_hash(data.password),
    )
    db.add(user)
    await db.flush()

    # Audit the registration
    await log_audit(
        db=db,
        user_id=user.id,
        entity_type="user",
        entity_id=user.id,
        action="create",
        new_value={"email": data.email, "full_name": data.full_name, "organization": data.organization},
    )

    # Create JWT and return JSON response with cookie
    token = create_access_token(data={"sub": str(user.id)})
    user_response = UserResponse.model_validate(user)
    response = JSONResponse(
        content=user_response.model_dump(mode="json"),
        status_code=status.HTTP_201_CREATED,
    )
    response.set_cookie(
        key="access_token",
        value=f"Bearer {token}",
        httponly=True,
        samesite="lax",
        secure=False,  # Set to True in production (HTTPS)
        max_age=3600,
    )
    return response


@router.post("/api/auth/login")
async def login(
    data: UserLogin,
    db: AsyncSession = Depends(get_db),
):
    """
    Authenticate a user and create a session via JWT cookie.

    SECURITY DECISION: Generic Error Messages
    We return "Invalid email or password" for BOTH wrong email and wrong
    password. This prevents user enumeration attacks.
    """
    result = await db.execute(select(User).where(User.email == data.email.lower().strip()))
    user = result.scalar_one_or_none()

    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # Audit the login
    await log_audit(
        db=db,
        user_id=user.id,
        entity_type="user",
        entity_id=user.id,
        action="login",
    )

    # Create JWT and return JSON response with cookie
    token = create_access_token(data={"sub": str(user.id)})
    user_response = UserResponse.model_validate(user)
    response = JSONResponse(content=user_response.model_dump(mode="json"))
    response.set_cookie(
        key="access_token",
        value=f"Bearer {token}",
        httponly=True,
        samesite="lax",
        secure=False,
        max_age=3600,
    )
    return response


@router.get("/api/auth/me")
async def get_me(user: User = Depends(get_current_user)):
    """
    Return the currently authenticated user's profile.

    DECISION: Dedicated /me Endpoint
    The SPA calls this on page load to check if the user has a valid session.
    If the cookie is valid, it returns user data. If not, get_current_user
    raises 401, telling the SPA to show the login page.

    ALTERNATIVES:
    - Decode JWT on the client: Would require a non-HTTP-only cookie or
      localStorage. Sacrifices XSS protection.
    - Store user data in a client-side cookie: Vulnerable to tampering.
      The server should always be the source of truth.
    """
    return UserResponse.model_validate(user)


@router.post("/api/auth/logout")
async def logout():
    """
    Log the user out by deleting the JWT cookie.

    DECISION: POST Method for Logout
    Logout is a state-changing operation (destroys session), so POST is more
    appropriate than GET. GET requests can be triggered by prefetching,
    crawlers, or <img> tags, which could accidentally log users out.
    """
    response = JSONResponse(content={"message": "Logged out successfully"})
    response.delete_cookie("access_token")
    return response
