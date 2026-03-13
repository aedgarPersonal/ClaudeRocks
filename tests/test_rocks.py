# =============================================================================
# Big Rocks API Tests
# =============================================================================
#
# These tests verify the CRUD operations for Big Rocks, including the
# business rule of maximum 3 rocks per day.
#
# TESTING PATTERN: Integration Tests
# These are integration tests — they exercise the full request/response
# cycle through FastAPI, including routing, validation, database operations,
# and authentication. They use a real (in-memory) database.
#
# COMPARISON:
# - Unit tests: Test one function in isolation (see test_matching.py)
# - Integration tests: Test multiple components working together (this file)
# - End-to-end tests: Test the entire app including the browser (not here)
# =============================================================================

import pytest


async def register_and_get_cookies(client, email="test@example.com"):
    """Helper to register a user and return auth cookies."""
    response = await client.post("/api/auth/register", data={
        "email": email,
        "password": "testpass123",
        "full_name": "Test User",
        "organization": "TestCorp",
    })
    return response.cookies


@pytest.mark.asyncio
async def test_create_rock(client):
    """Creating a Big Rock should redirect to my-rocks."""
    cookies = await register_and_get_cookies(client)
    response = await client.post("/api/rocks", data={
        "title": "Finalize Q2 roadmap",
        "description": "Review with stakeholders",
        "visibility": "public",
        "rock_number": "1",
    }, cookies=cookies)
    assert response.status_code == 302
    assert response.headers["location"] == "/my-rocks"


@pytest.mark.asyncio
async def test_max_three_rocks(client):
    """Cannot create more than 3 rocks per day."""
    cookies = await register_and_get_cookies(client)

    # Create 3 rocks
    for i in range(1, 4):
        response = await client.post("/api/rocks", data={
            "title": f"Rock {i}",
            "description": "",
            "visibility": "public",
            "rock_number": str(i),
        }, cookies=cookies)
        assert response.status_code == 302

    # Try to create a 4th
    response = await client.post("/api/rocks", data={
        "title": "Rock 4",
        "description": "",
        "visibility": "public",
        "rock_number": "4",
    }, cookies=cookies)
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_create_rock_requires_auth(client):
    """Creating a rock without authentication should fail."""
    response = await client.post("/api/rocks", data={
        "title": "Unauthorized rock",
        "description": "",
        "visibility": "public",
        "rock_number": "1",
    })
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_dashboard_shows_rocks(client):
    """Dashboard should be accessible for authenticated users."""
    cookies = await register_and_get_cookies(client)
    response = await client.get("/dashboard", cookies=cookies)
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_explore_page(client):
    """Explore page should be accessible for authenticated users."""
    cookies = await register_and_get_cookies(client)
    response = await client.get("/explore", cookies=cookies)
    assert response.status_code == 200
