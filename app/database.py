# =============================================================================
# Database Setup Module
# =============================================================================
#
# DECISION: SQLAlchemy with Async Support
# We use SQLAlchemy 2.0's async engine with aiosqlite for non-blocking
# database operations. This lets FastAPI handle other requests while
# waiting for database I/O.
#
# ALTERNATIVES CONSIDERED:
# - Synchronous SQLAlchemy: Simpler but blocks the event loop during DB calls,
#   reducing throughput under load.
# - Raw SQL with aiosqlite: Maximum control but loses ORM benefits like
#   relationship management, migration support, and query building.
# - Tortoise ORM: Async-native ORM, but smaller ecosystem and fewer learning
#   resources than SQLAlchemy.
#
# PATTERN: Repository/Unit of Work
# The get_db() dependency provides a session per request. FastAPI's dependency
# injection ensures the session is properly closed after each request.
# This is a simplified Unit of Work pattern — the session tracks changes
# and commits them atomically.
# =============================================================================

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

# --- Engine Creation ---
# The engine is the "home base" for the database. It maintains a pool of
# connections and handles the dialect (SQLite, PostgreSQL, etc.).
#
# connect_args={"check_same_thread": False} is SQLite-specific. SQLite
# normally only allows the thread that created a connection to use it.
# Since we're using async (which may switch threads), we disable this check.
# PostgreSQL doesn't need this setting.
engine = create_async_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=settings.DEBUG,  # Log all SQL statements in debug mode — great for learning!
)

# --- Session Factory ---
# A session factory creates new database sessions. Each session represents
# a "conversation" with the database — you can query, add, update, and
# delete within a session, then commit all changes at once.
#
# expire_on_commit=False means objects remain usable after commit without
# re-querying. This is important for returning data in API responses.
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


# --- Base Model Class ---
# All database models inherit from this class. SQLAlchemy uses it to
# track which tables exist and how they relate to each other.
#
# DECISION: DeclarativeBase (SQLAlchemy 2.0 style) vs declarative_base()
# DeclarativeBase is the modern approach that supports type annotations.
# The older declarative_base() function still works but is considered legacy.
class Base(DeclarativeBase):
    pass


async def create_tables():
    """
    Create all database tables defined by models that inherit from Base.

    DECISION: create_all() vs Alembic Migrations
    For learning/development, create_all() is simple — it creates tables
    if they don't exist. However, it CANNOT modify existing tables (e.g.,
    adding a column to an existing table).

    ALTERNATIVE: Alembic migrations track schema changes over time and can
    upgrade/downgrade databases. Essential for production but adds complexity.
    For a learning project, create_all() is sufficient. If you need to change
    the schema, delete the .db file and restart (losing all data).

    In production, you would:
    1. pip install alembic
    2. alembic init alembic
    3. alembic revision --autogenerate -m "description"
    4. alembic upgrade head
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_db():
    """
    FastAPI dependency that provides a database session per request.

    PATTERN: Dependency Injection
    FastAPI calls this function for each request that needs a database session.
    The 'yield' keyword makes this a generator — code before yield runs before
    the request handler, code after yield runs after (cleanup).

    This ensures:
    1. Each request gets its own isolated session
    2. The session is always closed, even if the request handler throws an error
    3. No manual session management needed in route handlers

    Usage in a route:
        @app.get("/items")
        async def get_items(db: AsyncSession = Depends(get_db)):
            # db is ready to use here
            ...
    """
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
