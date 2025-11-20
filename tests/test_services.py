"""
Test cases for service layer.

This module tests business logic, data validation,
and Redis integration.
"""

import pytest
import json
from unittest.mock import AsyncMock, patch
from redis.exceptions import RedisError

from app.services import UserService
from app.models import UserCreate, UserUpdate
from app.database import redis_manager


class TestUserService:
    """Test cases for UserService."""
    
    @pytest.fixture
    def user_service(self):
        """Create UserService instance for testing."""
        return UserService()
    
    @pytest.fixture
    def sample_user_data(self):
        """Sample user creation data."""
        return UserCreate(
            name="John Doe",
            email="john.doe@example.com",
            age=30,
            role="user"
        )
    
    @pytest.fixture
    def sample_user(self):
        """Sample user object."""
        from datetime import datetime
        return User(
            id="test-user-id",
            name="John Doe",
            email="john.doe@example.com",
            age=30,
            role="user",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
    
    @pytest.mark.asyncio
    async def test_create_user_success(self, user_service, sample_user_data):
        """Test successful user creation."""
        with patch.object(redis_manager, 'get') as mock_get, \
             patch.object(redis_manager, 'set') as mock_set:
            
            # Mock no existing user
            mock_get.return_value = None
            
            # Mock successful Redis operations
            mock_set.return_value = True
            
            user = await user_service.create_user(sample_user_data)
            
            assert user.name == sample_user_data.name
            assert user.email == sample_user_data.email
            assert user.age == sample_user_data.age
            assert user.role == sample_user_data.role
            assert user.id is not None
            
            # Verify Redis operations were called
            mock_get.assert_called_once()
            assert mock_set.call_count == 2  # user data + users list
    
    @pytest.mark.asyncio
    async def test_create_user_email_exists(self, user_service, sample_user_data):
        """Test user creation with existing email."""
        with patch.object(redis_manager, 'get') as mock_get:
            # Mock existing user
            mock_get.return_value = json.dumps({
                "id": "existing-id",
                "name": "Existing User",
                "email": "john.doe@example.com",
                "age": 25,
                "role": "user",
                "created_at": "2023-01-01T00:00:00",
                "updated_at": "2023-01-01T00:00:00"
            })
            
            with pytest.raises(ValueError, match="User with email .* already exists"):
                await user_service.create_user(sample_user_data)
    
    @pytest.mark.asyncio
    async def test_create_user_redis_error(self, user_service, sample_user_data):
        """Test user creation with Redis error."""
        with patch.object(redis_manager, 'get') as mock_get:
            mock_get.side_effect = RedisError("Redis connection failed")
            
            with pytest.raises(RedisError, match="Failed to create user"):
                await user_service.create_user(sample_user_data)
    
    @pytest.mark.asyncio
    async def test_get_user_success(self, user_service, sample_user):
        """Test successful user retrieval."""
        with patch.object(redis_manager, 'get') as mock_get:
            mock_get.return_value = sample_user.model_dump_json()
            
            user = await user_service.get_user("test-user-id")
            
            assert user is not None
            assert user.id == sample_user.id
            assert user.name == sample_user.name
            assert user.email == sample_user.email
    
    @pytest.mark.asyncio
    async def test_get_user_not_found(self, user_service):
        """Test user retrieval when user doesn't exist."""
        with patch.object(redis_manager, 'get') as mock_get:
            mock_get.return_value = None
            
            user = await user_service.get_user("non-existent-id")
            
            assert user is None
    
    @pytest.mark.asyncio
    async def test_get_user_redis_error(self, user_service):
        """Test user retrieval with Redis error."""
        with patch.object(redis_manager, 'get') as mock_get:
            mock_get.side_effect = RedisError("Redis connection failed")
            
            with pytest.raises(RedisError, match="Failed to get user"):
                await user_service.get_user("test-user-id")
    
    @pytest.mark.asyncio
    async def test_update_user_success(self, user_service, sample_user):
        """Test successful user update."""
        update_data = UserUpdate(name="John Smith", age=31)
        
        with patch.object(redis_manager, 'get') as mock_get, \
             patch.object(redis_manager, 'set') as mock_set:
            
            # Mock existing user
            mock_get.return_value = sample_user.model_dump_json()
            mock_set.return_value = True
            
            updated_user = await user_service.update_user("test-user-id", update_data)
            
            assert updated_user is not None
            assert updated_user.name == "John Smith"
            assert updated_user.age == 31
            assert updated_user.email == sample_user.email  # Unchanged
    
    @pytest.mark.asyncio
    async def test_update_user_not_found(self, user_service):
        """Test user update when user doesn't exist."""
        update_data = UserUpdate(name="John Smith")
        
        with patch.object(redis_manager, 'get') as mock_get:
            mock_get.return_value = None
            
            updated_user = await user_service.update_user("non-existent-id", update_data)
            
            assert updated_user is None
    
    @pytest.mark.asyncio
    async def test_update_user_email_conflict(self, user_service, sample_user):
        """Test user update with email conflict."""
        update_data = UserUpdate(email="existing@example.com")
        
        with patch.object(redis_manager, 'get') as mock_get:
            # Mock existing user
            mock_get.return_value = sample_user.model_dump_json()
            
            # Mock another user with the same email
            with patch.object(user_service, 'get_user_by_email') as mock_get_by_email:
                mock_get_by_email.return_value = User(
                    id="other-user-id",
                    name="Other User",
                    email="existing@example.com",
                    age=25,
                    role="user",
                    created_at=sample_user.created_at,
                    updated_at=sample_user.updated_at
                )
                
                with pytest.raises(ValueError, match="User with email .* already exists"):
                    await user_service.update_user("test-user-id", update_data)
    
    @pytest.mark.asyncio
    async def test_delete_user_success(self, user_service, sample_user):
        """Test successful user deletion."""
        with patch.object(redis_manager, 'get') as mock_get, \
             patch.object(redis_manager, 'delete') as mock_delete:
            
            # Mock existing user
            mock_get.return_value = sample_user.model_dump_json()
            mock_delete.return_value = True
            
            deleted = await user_service.delete_user("test-user-id")
            
            assert deleted is True
            assert mock_delete.call_count == 2  # user data + users list
    
    @pytest.mark.asyncio
    async def test_delete_user_not_found(self, user_service):
        """Test user deletion when user doesn't exist."""
        with patch.object(redis_manager, 'get') as mock_get:
            mock_get.return_value = None
            
            deleted = await user_service.delete_user("non-existent-id")
            
            assert deleted is False
    
    @pytest.mark.asyncio
    async def test_get_all_users_success(self, user_service, sample_user):
        """Test successful retrieval of all users."""
        with patch.object(redis_manager, 'get_all_keys') as mock_get_keys, \
             patch.object(redis_manager, 'get') as mock_get:
            
            # Mock user IDs
            mock_get_keys.return_value = ["users:list:test-user-id"]
            mock_get.side_effect = ["test-user-id", sample_user.model_dump_json()]
            
            users = await user_service.get_all_users()
            
            assert len(users) == 1
            assert users[0].id == sample_user.id
            assert users[0].name == sample_user.name
    
    @pytest.mark.asyncio
    async def test_get_users_paginated(self, user_service):
        """Test paginated user retrieval."""
        # Create sample users
        users = []
        for i in range(5):
            from datetime import datetime
            user = User(
                id=f"user-{i}",
                name=f"User {i}",
                email=f"user{i}@example.com",
                age=20 + i,
                role="user",
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            users.append(user)
        
        with patch.object(user_service, 'get_all_users') as mock_get_all:
            mock_get_all.return_value = users
            
            result = await user_service.get_users_paginated(page=1, per_page=3)
            
            assert len(result['users']) == 3
            assert result['total'] == 5
            assert result['page'] == 1
            assert result['per_page'] == 3
            assert result['total_pages'] == 2
    
    @pytest.mark.asyncio
    async def test_get_user_by_email_success(self, user_service, sample_user):
        """Test successful user retrieval by email."""
        with patch.object(user_service, 'get_all_users') as mock_get_all:
            mock_get_all.return_value = [sample_user]
            
            user = await user_service.get_user_by_email("john.doe@example.com")
            
            assert user is not None
            assert user.email == "john.doe@example.com"
    
    @pytest.mark.asyncio
    async def test_get_user_by_email_not_found(self, user_service):
        """Test user retrieval by email when user doesn't exist."""
        with patch.object(user_service, 'get_all_users') as mock_get_all:
            mock_get_all.return_value = []
            
            user = await user_service.get_user_by_email("nonexistent@example.com")
            
            assert user is None

