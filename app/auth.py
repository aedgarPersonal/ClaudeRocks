# =============================================================================
# Authentication Module
# =============================================================================
#
# DECISION: JWT-Based Authentication
# JSON Web Tokens (JWT) provide stateless authentication. The server creates
# a signed token containing the user's identity, and the client sends it
# with every request. The server verifies the signature without needing to
# look up session data.
#
# HOW JWT WORKS:
# 1. User sends email + password to /login
# 2. Server verifies password hash
# 3. Server creates a JWT containing {sub: user_id, exp: expiration_time}
# 4. Server signs the JWT with SECRET_KEY using HMAC-SHA256
# 5. Client stores the JWT (in a cookie or localStorage)
# 6. Client sends JWT with every request (Authorization header or cookie)
# 7. Server verifies the signature and extracts the user_id
#
# ALTERNATIVES CONSIDERED:
# - Session-based auth: Server stores session data (in memory, Redis, or DB).
#   Simpler to implement, easier to revoke, but requires shared state across
#   servers (problematic for horizontal scaling).
# - OAuth2 with external IdP (Google, Okta): Most secure for production.
#   Delegates password management to experts. But adds external dependency
#   and complexity. Would be the RIGHT choice for a real enterprise app.
# - API keys: Simple but not suitable for interactive web apps. Better for
#   machine-to-machine communication.
#
# SECURITY CONSIDERATIONS:
# - Passwords are hashed with bcrypt (adaptive hashing, resistant to brute force)
# - Tokens expire after 60 minutes (configurable)
# - Tokens are stored in HTTP-only cookies (not accessible to JavaScript)
# - In production, add: refresh tokens, token revocation, rate limiting
# =============================================================================

from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.config import settings
from app.database import get_db
from app.models import User

# --- Password Hashing ---
# DECISION: bcrypt for password hashing
# bcrypt is an adaptive hashing algorithm — it's intentionally slow to make
# brute-force attacks impractical. The "cost factor" can be increased over
# time as hardware gets faster.
#
# ALTERNATIVES:
# - SHA256/SHA512: Fast hash functions. TOO fast for passwords — an attacker
#   can try billions of hashes per second.
# - Argon2: Winner of the Password Hashing Competition. Newer and arguably
#   better than bcrypt (memory-hard, resistant to GPU attacks). Less widely
#   supported in older systems.
# - scrypt: Memory-hard like Argon2. Good but less standardized.
# - passlib: A higher-level wrapper around bcrypt and other algorithms.
#   Provides a nice CryptContext API but has compatibility issues with
#   newer bcrypt versions (5.x). Using bcrypt directly is simpler and
#   more reliable.
#
# We use the bcrypt library directly for maximum compatibility.

# --- OAuth2 Scheme ---
# This tells FastAPI where to find the JWT token in requests.
# tokenUrl="/api/auth/login" is used for the auto-generated Swagger docs.
# In our app, we primarily use cookies for the token, but this enables
# the Swagger UI's "Authorize" button for API testing.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login", auto_error=False)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Compare a plain-text password against a bcrypt hash.

    bcrypt internally:
    1. Extracts the salt and cost factor from the stored hash
    2. Hashes the plain-text password with the same salt and cost
    3. Compares the result (bcrypt.checkpw uses constant-time comparison
       to prevent timing attacks)
    """
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed_password.encode("utf-8"),
    )


def get_password_hash(password: str) -> str:
    """
    Hash a plain-text password using bcrypt.

    The resulting hash includes:
    - Algorithm identifier ($2b$)
    - Cost factor ($12$ by default — 2^12 iterations)
    - 22-character salt (randomly generated)
    - 31-character hash

    Example: $2b$12$LJ3m4ys3Lz.J4K5v8Kz.aOZGHk9N5y2v8Kb9L.Jm4K5v8Kz.aO
    """
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a signed JWT token.

    ANATOMY OF A JWT:
    A JWT has three parts separated by dots: header.payload.signature

    Header: {"alg": "HS256", "typ": "JWT"} — algorithm and token type
    Payload: {"sub": "user_id", "exp": 1234567890} — claims (data)
    Signature: HMAC-SHA256(header + "." + payload, SECRET_KEY)

    The token is NOT encrypted — anyone can decode the payload. The signature
    only ensures the payload hasn't been tampered with. Never put secrets
    (passwords, API keys) in JWT payloads.
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


async def get_current_user(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    FastAPI dependency that extracts and validates the current user from
    the JWT token in the request cookie.

    DECISION: Cookie-based token storage
    We store the JWT in an HTTP-only cookie rather than localStorage.

    SECURITY COMPARISON:
    - HTTP-only cookie: Not accessible to JavaScript (XSS-resistant),
      automatically sent with every request, vulnerable to CSRF.
    - localStorage: Accessible to JavaScript (XSS-vulnerable), must be
      manually added to requests, not vulnerable to CSRF.
    - sessionStorage: Like localStorage but cleared when tab closes.

    For a server-rendered app, cookies are the standard approach. For a
    pure SPA with API backend, localStorage + Authorization header is common.

    CSRF MITIGATION: In production, add CSRF tokens to forms. Our app is
    lower risk since it requires authentication and doesn't perform
    destructive cross-origin actions.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Not authenticated",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # Try to get token from cookie first, then Authorization header
    token = request.cookies.get("access_token")
    if token and token.startswith("Bearer "):
        token = token[7:]
    elif not token:
        # Fallback to Authorization header (for API/Swagger usage)
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header[7:]

    if not token:
        raise credentials_exception

    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    result = await db.execute(select(User).where(User.id == int(user_id)))
    user = result.scalar_one_or_none()
    if user is None:
        raise credentials_exception

    return user


async def get_optional_user(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> Optional[User]:
    """
    Like get_current_user but returns None instead of raising an exception.
    Useful for pages that work differently for logged-in vs anonymous users.
    """
    try:
        return await get_current_user(request, db)
    except HTTPException:
        return None
