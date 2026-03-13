# =============================================================================
# Matching Service Tests
# =============================================================================
#
# These tests verify the TF-IDF similarity matching works correctly.
# We test the matching_service directly (unit tests) without HTTP or database.
#
# DECISION: Unit Tests for Business Logic
# The matching service is pure logic (text in, scores out) with no side
# effects. This makes it ideal for unit testing — fast, deterministic,
# no database or HTTP setup needed.
# =============================================================================

import pytest

from app.services.matching_service import find_similar_rocks


def test_similar_rocks_found():
    """Rocks with overlapping terms should have high similarity."""
    target = "Improve customer onboarding experience"
    candidates = [
        {"id": 1, "text": "Redesign new user onboarding flow", "title": "Onboarding", "user_name": "Alice", "user_id": 2, "rock_date": "2024-01-01"},
        {"id": 2, "text": "Quarterly budget review and planning", "title": "Budget", "user_name": "Bob", "user_id": 3, "rock_date": "2024-01-01"},
    ]
    results = find_similar_rocks(target, candidates, threshold=0.05)

    # The onboarding rock should match
    assert len(results) >= 1
    assert results[0]["id"] == 1
    assert results[0]["similarity_score"] > 0


def test_no_matches_below_threshold():
    """Completely unrelated rocks should not match."""
    target = "Implement new payment gateway integration"
    candidates = [
        {"id": 1, "text": "Office holiday party planning", "title": "Party", "user_name": "Alice", "user_id": 2, "rock_date": "2024-01-01"},
    ]
    results = find_similar_rocks(target, candidates, threshold=0.5)
    assert len(results) == 0


def test_empty_candidates():
    """Empty candidate list returns empty results."""
    results = find_similar_rocks("Some target text", [])
    assert results == []


def test_results_sorted_by_score():
    """Results should be sorted by similarity score, highest first."""
    target = "Customer feedback analysis and reporting"
    candidates = [
        {"id": 1, "text": "Quarterly financial reporting dashboard", "title": "Reporting", "user_name": "Alice", "user_id": 2, "rock_date": "2024-01-01"},
        {"id": 2, "text": "Customer satisfaction survey analysis reporting", "title": "Survey", "user_name": "Bob", "user_id": 3, "rock_date": "2024-01-01"},
        {"id": 3, "text": "New office furniture procurement", "title": "Furniture", "user_name": "Carol", "user_id": 4, "rock_date": "2024-01-01"},
    ]
    results = find_similar_rocks(target, candidates, threshold=0.01)

    if len(results) >= 2:
        # Scores should be in descending order
        for i in range(len(results) - 1):
            assert results[i]["similarity_score"] >= results[i + 1]["similarity_score"]


def test_identical_text_has_high_score():
    """Identical text should produce a perfect or near-perfect similarity score."""
    target = "Launch new product marketing campaign"
    candidates = [
        {"id": 1, "text": "Launch new product marketing campaign", "title": "Launch", "user_name": "Alice", "user_id": 2, "rock_date": "2024-01-01"},
    ]
    results = find_similar_rocks(target, candidates, threshold=0.0)

    assert len(results) == 1
    # Identical texts should have very high similarity (close to 1.0)
    assert results[0]["similarity_score"] > 0.9
