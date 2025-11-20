"""
Pytest configuration and fixtures for testing.

This module provides common fixtures and configuration
for all test modules.
"""

import asyncio
import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from httpx import AsyncClient
import redis.asyncio as redis

from app.main import app
from app.database import redis_manager
from app.config import settings


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def client():
    """Create a test client for the FastAPI application."""
    return TestClient(app)


@pytest.fixture
async def async_client():
    """Create an async test client for the FastAPI application."""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest.fixture
async def redis_client():
    """Create a Redis client for testing."""
    redis_client = redis.Redis(
        host=settings.redis_host,
        port=settings.redis_port,
        db=settings.redis_db,
        decode_responses=True
    )
    yield redis_client
    await redis_client.close()


@pytest.fixture
async def clean_redis(redis_client):
    """Clean Redis database before each test."""
    await redis_client.flushdb()
    yield
    await redis_client.flushdb()


@pytest.fixture
def sample_user_data():
    """Sample user data for testing."""
    return {
        "name": "John Doe",
        "email": "john.doe@example.com",
        "age": 30,
        "role": "user"
    }


@pytest.fixture
def sample_user_update_data():
    """Sample user update data for testing."""
    return {
        "name": "John Smith",
        "age": 31
    }

