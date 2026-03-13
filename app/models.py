# =============================================================================
# Database Models
# =============================================================================
#
# DECISION: Model Design Philosophy
# Each model maps to a database table. We use SQLAlchemy's ORM to define
# columns, relationships, and constraints declaratively.
#
# NAMING CONVENTION:
# - Tables: plural snake_case (users, big_rocks, audit_logs)
# - Models: singular PascalCase (User, BigRock, AuditLog)
# - Foreign keys: <related_table_singular>_id (user_id, rock_id)
#
# ALTERNATIVES CONSIDERED for schema design:
# - Document store (MongoDB): Flexible schema but loses referential integrity.
#   For structured data like this, relational is a better fit.
# - Event sourcing: Store every change as an event, derive state from events.
#   Very powerful for audit trails but complex. We use a simpler audit_logs
#   table alongside mutable entities.
# =============================================================================

from datetime import datetime, date
from sqlalchemy import (
    Column, Integer, String, Text, Boolean, DateTime, Date,
    ForeignKey, Float, Enum as SQLEnum
)
from sqlalchemy.orm import relationship
import enum

from app.database import Base


class Visibility(str, enum.Enum):
    """
    DECISION: Visibility Levels for Big Rocks

    ALTERNATIVES CONSIDERED:
    - Boolean is_public: Simple but no middle ground. What if you want
      team-only visibility later?
    - Role-based visibility: More granular but requires a roles system.
    - Tag-based sharing: Flexible but complex to implement and query.

    We chose a simple enum with two values (public/private) that can be
    extended to include 'team' or 'department' later without schema changes.
    """
    PUBLIC = "public"
    PRIVATE = "private"


class User(Base):
    """
    User model representing an executive in the organization.

    DECISION: What user data to store
    We store the minimum needed: email for login, name for display, hashed
    password for authentication, and organization for grouping.

    SECURITY NOTE: We NEVER store plain-text passwords. The password_hash
    field contains a bcrypt hash that is computationally expensive to reverse.
    See auth.py for the hashing implementation.
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    # DECISION: Organization field for multi-tenancy
    # A simple string field lets users from the same org find each other.
    # ALTERNATIVE: Separate Organization model with foreign key for more
    # structure (logo, settings, admin). Overkill for this learning project.
    organization = Column(String(255), nullable=False)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # --- Relationships ---
    # DECISION: SQLAlchemy relationship() vs manual joins
    # relationship() provides convenient access to related objects:
    #   user.big_rocks  →  list of BigRock objects
    # Without it, you'd need to manually query BigRock.filter_by(user_id=user.id)
    # The back_populates parameter creates a bidirectional link.
    big_rocks = relationship("BigRock", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")


class BigRock(Base):
    """
    A Big Rock represents a major initiative or priority for a given day.

    DECISION: One row per rock vs. JSON array
    Each Big Rock is its own row, linked to a user and date. This allows:
    1. Individual visibility settings per rock
    2. Independent audit trails per rock
    3. Efficient similarity queries across all rocks
    4. SQL-level filtering and aggregation

    ALTERNATIVE: Store all 3 rocks as a JSON array in one row per user/date.
    Simpler structure but makes similarity matching and per-rock visibility
    much harder. JSON fields also lose database-level constraints.

    CONSTRAINT: Max 3 rocks per user per day is enforced at the application
    level (in the route handler) rather than at the database level.
    ALTERNATIVE: A database trigger or check constraint could enforce this,
    but application-level validation provides better error messages and is
    easier to understand and modify.
    """
    __tablename__ = "big_rocks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    # DECISION: Separate title and description fields
    # Title is short (for cards/lists), description is detailed (for matching).
    # ALTERNATIVE: Single text field — simpler but harder to display in
    # compact UI layouts and reduces matching quality.
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    # DECISION: Date field for "which day"
    # Using SQL Date type (not DateTime) because Big Rocks are daily items.
    # This makes it easy to query "all rocks for March 15" without time math.
    rock_date = Column(Date, nullable=False, default=date.today)
    visibility = Column(SQLEnum(Visibility), default=Visibility.PUBLIC, nullable=False)
    # DECISION: rock_number (1-3) for ordering
    # Explicit numbering lets users prioritize their Big Rocks.
    # ALTERNATIVE: Rely on creation order — fragile if rocks are deleted/recreated.
    rock_number = Column(Integer, nullable=False)  # 1, 2, or 3
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # --- Relationships ---
    user = relationship("User", back_populates="big_rocks")


class AuditLog(Base):
    """
    Immutable audit trail for all data modifications.

    DECISION: Audit Strategy — Separate Table
    Every create, update, and delete operation is logged here with before/after
    values. This provides a complete history of changes.

    ALTERNATIVES CONSIDERED:
    - Event Sourcing: Store events, derive state. Most complete audit trail
      but requires rebuilding state from events (complex, slow for reads).
    - Database triggers: Automatic logging but database-specific, harder to
      test, and can't capture application-level context (who, why).
    - Soft deletes only: Mark records as deleted instead of removing them.
      Simple but doesn't track updates, only deletes.
    - Temporal tables (SQL Server/PostgreSQL): Built-in versioning at the
      database level. Powerful but vendor-specific.

    Our approach: Application-level logging to a dedicated table. It's
    portable, testable, and captures rich context (user, action, before/after).

    IMPORTANT: Audit logs should NEVER be modified or deleted. In production,
    consider write-only database permissions for the audit table.
    """
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    # Who performed the action
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    # What type of entity was affected
    entity_type = Column(String(50), nullable=False)  # "big_rock", "user", etc.
    # Which specific entity (its ID)
    entity_id = Column(Integer, nullable=True)
    # What happened
    action = Column(String(20), nullable=False)  # "create", "update", "delete"
    # Snapshot of the data before the change (JSON string)
    old_value = Column(Text, nullable=True)
    # Snapshot of the data after the change (JSON string)
    new_value = Column(Text, nullable=True)
    # When it happened
    timestamp = Column(DateTime, default=datetime.utcnow)
    # Additional context (IP address, user agent, etc.)
    metadata_ = Column("metadata", Text, nullable=True)


class Notification(Base):
    """
    In-app notifications for Big Rock matches.

    DECISION: Notification Delivery — In-App with Polling
    Notifications are stored in the database and fetched when the user
    loads the page or polls for updates.

    ALTERNATIVES CONSIDERED:
    - WebSockets: Real-time push notifications. More responsive but requires
      persistent connections, more complex server infrastructure, and a
      WebSocket-capable deployment environment.
    - Server-Sent Events (SSE): One-way real-time stream. Simpler than
      WebSockets but still requires persistent connections.
    - Email notifications: Reliable delivery but slow, and users may not
      check email frequently during work.
    - Push notifications (browser): Great UX but requires service worker
      setup and user permission grants.

    Polling is the simplest approach that works. The frontend periodically
    checks for new notifications. For production, SSE or WebSockets would
    provide better UX.
    """
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    # The user who receives the notification
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    # The Big Rock that triggered the match
    source_rock_id = Column(Integer, ForeignKey("big_rocks.id"), nullable=True)
    # The matching user's Big Rock
    matched_rock_id = Column(Integer, ForeignKey("big_rocks.id"), nullable=True)
    # Human-readable notification message
    message = Column(Text, nullable=False)
    # Similarity score (0.0 to 1.0) for transparency
    similarity_score = Column(Float, nullable=True)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # --- Relationships ---
    user = relationship("User", back_populates="notifications")
    source_rock = relationship("BigRock", foreign_keys=[source_rock_id])
    matched_rock = relationship("BigRock", foreign_keys=[matched_rock_id])
