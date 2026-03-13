# =============================================================================
# Authentication Routes
# =============================================================================
#
# DECISION: Server-Side Rendered Forms + API Endpoints
# We provide both:
# 1. HTML form pages (GET /login, GET /register) for the web UI
# 2. API endpoints (POST /api/auth/login, POST /api/auth/register) for
#    form submissions and potential future mobile/SPA clients
#
# This hybrid approach lets us serve a working web app while also having
# a clean API that could be consumed by other clients.
#
# ROUTE NAMING CONVENTION:
# - /login, /register → HTML pages (return templates)
# - /api/auth/* → JSON API endpoints (return JSON)
# This separation makes it clear which routes return HTML vs JSON.
# =============================================================================

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Request, Form, status
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import User
from app.auth import get_password_hash, verify_password, create_access_token, get_optional_user
from app.services.audit_service import log_audit

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


# =============================================================================
# HTML Page Routes
# =============================================================================

@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request, user: User | None = Depends(get_optional_user)):
    """Render the login page. Redirect to dashboard if already logged in."""
    if user:
        return RedirectResponse(url="/dashboard", status_code=302)
    return templates.TemplateResponse("login.html", {
        "request": request,
        "error": request.query_params.get("error"),
    })


@router.get("/register", response_class=HTMLResponse)
async def register_page(request: Request, user: User | None = Depends(get_optional_user)):
    """Render the registration page. Redirect to dashboard if already logged in."""
    if user:
        return RedirectResponse(url="/dashboard", status_code=302)
    return templates.TemplateResponse("register.html", {
        "request": request,
        "error": request.query_params.get("error"),
    })


# =============================================================================
# API Routes
# =============================================================================

@router.post("/api/auth/register")
async def register(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    full_name: str = Form(...),
    organization: str = Form(...),
    db: AsyncSession = Depends(get_db),
):
    """
    Register a new user account.

    DECISION: Form-based registration (not JSON)
    We accept form data (application/x-www-form-urlencoded) because our
    frontend uses HTML forms. JSON would be more common for pure APIs.
    FastAPI supports both via Form() and Body() parameters.

    VALIDATION:
    - Email must be unique (checked against database)
    - Password is hashed before storage (never stored in plain text)
    - All fields are required (enforced by Form(...) — the ... means required)

    SECURITY NOTE: In production, add:
    - Email verification (send confirmation link)
    - Password strength requirements (length, complexity)
    - Rate limiting (prevent automated registration)
    - CAPTCHA for bot prevention
    """
    # Check if email already exists
    result = await db.execute(select(User).where(User.email == email))
    if result.scalar_one_or_none():
        return RedirectResponse(
            url="/register?error=Email already registered",
            status_code=302,
        )

    # Create the user with a hashed password
    user = User(
        email=email,
        full_name=full_name,
        organization=organization,
        password_hash=get_password_hash(password),
    )
    db.add(user)
    await db.flush()  # Assigns the ID without committing

    # Audit the registration
    await log_audit(
        db=db,
        user_id=user.id,
        entity_type="user",
        entity_id=user.id,
        action="create",
        new_value={"email": email, "full_name": full_name, "organization": organization},
    )

    # Create JWT and set cookie
    token = create_access_token(data={"sub": str(user.id)})
    response = RedirectResponse(url="/dashboard", status_code=302)
    # DECISION: Cookie security settings
    # httponly=True: JavaScript cannot access this cookie (XSS protection)
    # samesite="lax": Cookie is sent on same-site requests and top-level
    #   navigations (link clicks). "strict" would break OAuth redirects.
    # secure=False: Allow HTTP in development. Set True in production (HTTPS only).
    # max_age: Cookie expires when the JWT expires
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
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: AsyncSession = Depends(get_db),
):
    """
    Authenticate a user and create a session via JWT cookie.

    SECURITY DECISION: Generic Error Messages
    We return "Invalid email or password" for BOTH wrong email and wrong
    password. This prevents attackers from determining which emails are
    registered (user enumeration).

    ALTERNATIVE: Specific messages ("Email not found" / "Wrong password")
    are more user-friendly but reveal information to attackers.
    """
    # Find user by email
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if not user or not verify_password(password, user.password_hash):
        return RedirectResponse(
            url="/login?error=Invalid email or password",
            status_code=302,
        )

    # Audit the login
    await log_audit(
        db=db,
        user_id=user.id,
        entity_type="user",
        entity_id=user.id,
        action="login",
    )

    # Create JWT and set cookie
    token = create_access_token(data={"sub": str(user.id)})
    response = RedirectResponse(url="/dashboard", status_code=302)
    response.set_cookie(
        key="access_token",
        value=f"Bearer {token}",
        httponly=True,
        samesite="lax",
        secure=False,
        max_age=3600,
    )
    return response


@router.get("/logout")
async def logout(request: Request):
    """
    Log the user out by deleting the JWT cookie.

    DECISION: Cookie Deletion for Logout
    Since JWTs are stateless, we can't "invalidate" them on the server.
    We simply delete the cookie from the browser. The token technically
    remains valid until it expires, but without the cookie, the browser
    won't send it.

    ALTERNATIVE: Token Blacklisting
    Maintain a set of revoked token IDs (jti claim) in Redis or the database.
    Check every request against the blacklist. This is more secure but adds
    complexity and defeats the "stateless" benefit of JWTs.

    For this learning app, cookie deletion is sufficient. In production,
    consider short-lived access tokens + refresh token rotation.
    """
    response = RedirectResponse(url="/login", status_code=302)
    response.delete_cookie("access_token")
    return response
