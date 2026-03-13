# =============================================================================
# Test Configuration — Shared Fixtures
# =============================================================================
#
# DECISION: pytest Fixtures for Test Setup
# pytest fixtures provide reusable setup/teardown logic that is automatically
# injected into test functions. This is cleaner than setUp/tearDown methods
# in unittest.TestCase.
#
# KEY CONCEPTS:
# - Fixtures are functions decorated with @pytest.fixture
# - Tests request fixtures by including them as function parameters
# - Fixtures can have different scopes: function (default), class, module, session
# - The conftest.py file makes fixtures available to ALL tests in the directory
#
# TEST DATABASE STRATEGY:
# We use an in-memory SQLite database for tests. This ensures:
# 1. Tests are fast (no disk I/O)
# 2. Tests are isolated (fresh database each time)
# 3. Tests don't affect the development database
# 4. Tests can run in parallel without conflicts
# =============================================================================

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from app.database import Base, get_db
from app.main import app


# In-memory SQLite for test isolation
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest_asyncio.fixture
async def db_session():
    """
    Create a fresh in-memory database for each test.

    DECISION: Function-Scoped Fixture (one DB per test)
    Each test gets its own database. This provides complete isolation —
    one test's data never leaks into another.

    ALTERNATIVE: Session-scoped fixture (one DB for all tests).
    Faster but tests can interfere with each other. Order-dependent
    test failures are extremely hard to debug.
    """
    engine = create_async_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with session_factory() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest_asyncio.fixture
async def client(db_session):
    """
    Create a test HTTP client with the test database injected.

    DECISION: Dependency Override for Testing
    FastAPI's dependency injection lets us swap the real database with
    our test database. The application code doesn't need to know it's
    being tested — it just uses whatever get_db() returns.

    This is a powerful pattern: production code depends on abstractions
    (the get_db function), and tests provide a different implementation.
    """
    async def override_get_db():
        try:
            yield db_session
            await db_session.commit()
        except Exception:
            await db_session.rollback()
            raise

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
        follow_redirects=False,
    ) as ac:
        yield ac

    app.dependency_overrides.clear()
