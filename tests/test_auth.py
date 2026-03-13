# =============================================================================
# Authentication Tests
# =============================================================================
#
# DECISION: Test Structure — Arrange, Act, Assert (AAA)
# Each test follows the AAA pattern:
# 1. Arrange: Set up test data and preconditions
# 2. Act: Perform the action being tested
# 3. Assert: Verify the expected outcome
#
# WHY THESE TESTS MATTER:
# Authentication is a security-critical feature. Bugs here could allow
# unauthorized access to the application. Tests ensure:
# - Registration creates accounts correctly
# - Login validates credentials properly
# - Protected routes reject unauthenticated requests
# - Duplicate emails are rejected
# =============================================================================

import pytest


@pytest.mark.asyncio
async def test_register_success(client):
    """New users can register and are redirected to the dashboard."""
    response = await client.post("/api/auth/register", data={
        "email": "test@example.com",
        "password": "testpass123",
        "full_name": "Test User",
        "organization": "TestCorp",
    })
    # Successful registration redirects to dashboard
    assert response.status_code == 302
    assert response.headers["location"] == "/dashboard"
    # JWT cookie should be set
    assert "access_token" in response.cookies


@pytest.mark.asyncio
async def test_register_duplicate_email(client):
    """Duplicate email registration is rejected."""
    # Register first user
    await client.post("/api/auth/register", data={
        "email": "dupe@example.com",
        "password": "pass123",
        "full_name": "First User",
        "organization": "TestCorp",
    })
    # Try to register with the same email
    response = await client.post("/api/auth/register", data={
        "email": "dupe@example.com",
        "password": "pass456",
        "full_name": "Second User",
        "organization": "TestCorp",
    })
    assert response.status_code == 302
    assert "error=" in response.headers["location"]


@pytest.mark.asyncio
async def test_login_success(client):
    """Registered users can log in with correct credentials."""
    # Register
    await client.post("/api/auth/register", data={
        "email": "login@example.com",
        "password": "mypassword",
        "full_name": "Login User",
        "organization": "TestCorp",
    })
    # Login
    response = await client.post("/api/auth/login", data={
        "email": "login@example.com",
        "password": "mypassword",
    })
    assert response.status_code == 302
    assert response.headers["location"] == "/dashboard"


@pytest.mark.asyncio
async def test_login_wrong_password(client):
    """Login with wrong password is rejected."""
    # Register
    await client.post("/api/auth/register", data={
        "email": "wrong@example.com",
        "password": "correct",
        "full_name": "User",
        "organization": "TestCorp",
    })
    # Login with wrong password
    response = await client.post("/api/auth/login", data={
        "email": "wrong@example.com",
        "password": "incorrect",
    })
    assert response.status_code == 302
    assert "error=" in response.headers["location"]


@pytest.mark.asyncio
async def test_dashboard_requires_auth(client):
    """Dashboard redirects to login for unauthenticated users."""
    response = await client.get("/dashboard")
    assert response.status_code == 401 or response.status_code == 302


@pytest.mark.asyncio
async def test_logout(client):
    """Logout clears the auth cookie."""
    response = await client.get("/logout")
    assert response.status_code == 302
    assert response.headers["location"] == "/login"
