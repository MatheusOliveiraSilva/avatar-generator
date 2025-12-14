"""Pytest configuration and fixtures."""

import pytest


@pytest.fixture
def sample_data():
    """Sample data fixture for testing."""
    return {"test": "data"}


# Additional fixtures will be added in Phase 1

