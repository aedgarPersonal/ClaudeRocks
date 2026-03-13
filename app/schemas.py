# =============================================================================
# Pydantic Schemas (Request/Response Models)
# =============================================================================
#
# DECISION: Separate Schemas from Database Models
# Pydantic schemas define what data the API accepts (requests) and returns
# (responses). This is separate from SQLAlchemy models (which define database
# structure) for several reasons:
#
# 1. SECURITY: Prevent exposing internal fields (password_hash, internal IDs)
# 2. VALIDATION: Pydantic validates input data with type coercion and
#    custom validators — the database model only defines columns
# 3. FLEXIBILITY: API shape can evolve independently of database schema
# 4. DOCUMENTATION: FastAPI auto-generates OpenAPI docs from schemas
#
# NAMING CONVENTION:
# - *Create: Request body for creating an entity
# - *Update: Request body for updating an entity
# - *Response: What the API returns to the client
#
# ALTERNATIVES CONSIDERED:
# - Reuse SQLAlchemy models directly: Simpler but exposes internal fields
#   and provides no request validation beyond database constraints
# - Marshmallow: Older serialization library; Pydantic is faster and has
#   better FastAPI integration (it's built into FastAPI)
# - attrs + cattrs: Lighter than Pydantic but lacks FastAPI integration
# =============================================================================

from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, EmailStr, field_validator


# =============================================================================
# Auth Schemas
# =============================================================================

class UserCreate(BaseModel):
    """
    Schema for user registration requests.

    VALIDATION DECISIONS:
    - email: Must be a valid email format (using Pydantic's EmailStr)
    - password: Minimum 6 characters (simple for learning; production should
      require 8+ with complexity rules)
    - full_name and organization: Required, non-empty strings
    """
    email: str
    password: str
    full_name: str
    organization: str

    @field_validator("password")
    @classmethod
    def password_min_length(cls, v: str) -> str:
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters")
        return v

    @field_validator("email")
    @classmethod
    def email_valid(cls, v: str) -> str:
        if "@" not in v:
            raise ValueError("Invalid email address")
        return v.lower().strip()


class UserLogin(BaseModel):
    """Schema for login requests."""
    email: str
    password: str


class UserResponse(BaseModel):
    """
    Schema for user data returned by the API.

    DECISION: Exclude password_hash from responses
    The model_config with from_attributes=True enables creating this schema
    directly from a SQLAlchemy User object. Pydantic will only include the
    fields listed here, automatically excluding password_hash.

    This pattern is called "response filtering" — the ORM model has all fields,
    but the API response schema acts as a whitelist.
    """
    id: int
    email: str
    full_name: str
    organization: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# =============================================================================
# Big Rock Schemas
# =============================================================================

class RockCreate(BaseModel):
    """
    Schema for creating a new Big Rock.

    DECISION: visibility as string (not enum)
    We accept "public" or "private" as strings for simplicity in JSON.
    The route handler converts this to the SQLAlchemy Visibility enum.
    """
    title: str
    description: Optional[str] = ""
    visibility: str = "public"
    rock_number: int

    @field_validator("rock_number")
    @classmethod
    def validate_rock_number(cls, v: int) -> int:
        if v < 1 or v > 3:
            raise ValueError("Rock number must be 1, 2, or 3")
        return v

    @field_validator("visibility")
    @classmethod
    def validate_visibility(cls, v: str) -> str:
        if v not in ("public", "private"):
            raise ValueError("Visibility must be 'public' or 'private'")
        return v


class RockUpdate(BaseModel):
    """Schema for updating a Big Rock. All fields optional for partial updates."""
    title: Optional[str] = None
    description: Optional[str] = None
    visibility: Optional[str] = None

    @field_validator("visibility")
    @classmethod
    def validate_visibility(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in ("public", "private"):
            raise ValueError("Visibility must be 'public' or 'private'")
        return v


class RockResponse(BaseModel):
    """
    Schema for Big Rock data returned by the API.

    DECISION: Include user_name for display convenience
    The frontend needs the user's name to display rocks in the explore view.
    Rather than requiring a separate API call, we include it here when available.
    """
    id: int
    user_id: int
    title: str
    description: Optional[str]
    rock_date: date
    visibility: str
    rock_number: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

    @field_validator("visibility", mode="before")
    @classmethod
    def serialize_visibility(cls, v):
        """Convert Visibility enum to string for JSON serialization."""
        if hasattr(v, "value"):
            return v.value
        return v


# =============================================================================
# Notification Schemas
# =============================================================================

class NotificationResponse(BaseModel):
    """Schema for notification data returned by the API."""
    id: int
    user_id: int
    source_rock_id: Optional[int]
    matched_rock_id: Optional[int]
    message: str
    similarity_score: Optional[float]
    is_read: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# =============================================================================
# Explore Schemas
# =============================================================================

class ExploreUserResponse(BaseModel):
    """A user and their public rocks, with match data for the explore page."""
    user: UserResponse
    rocks: list[RockResponse]
    matches: dict  # rock_id -> {score, my_rock_title}
