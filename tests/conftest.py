"""
Configuration des tests avec fixtures partagées
"""
import pytest
import asyncio
from typing import AsyncGenerator
from httpx import AsyncClient
from tortoise import Tortoise
from tortoise.contrib.test import finalizer, initializer
from app.main import app
from app.models import User
from app.utils.auth import create_access_token, hash_key
from app.core.config import settings


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function", autouse=True)
async def initialize_tests():
    """Initialize test database"""
    initializer(["app.models"])
    yield
    finalizer()


@pytest.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    """Create test client"""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest.fixture
async def test_user() -> User:
    """Create a test user"""
    user_data = {
        "alias": "TestUser",
        "region": "Test Region",
        "key_hash": hash_key("test_key_123"),
        "avatar": {"color": "#FF0000", "emoji": "👻"}
    }
    user = await User.create(**user_data)
    return user


@pytest.fixture
async def auth_headers(test_user: User) -> dict:
    """Create authentication headers for test user"""
    access_token = create_access_token(subject=str(test_user.id))
    return {"Authorization": f"Bearer {access_token}"}


@pytest.fixture
async def another_test_user() -> User:
    """Create another test user"""
    user_data = {
        "alias": "AnotherUser",
        "region": "Another Region",
        "key_hash": hash_key("another_test_key_456"),
        "avatar": {"color": "#00FF00", "emoji": "🤖"}
    }
    user = await User.create(**user_data)
    return user