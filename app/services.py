"""
Business logic services for the FastAPI application.

This module contains the core business logic with proper error handling,
data validation, and Redis integration.
"""

import json
import logging
import uuid
from datetime import datetime
from typing import List, Optional, Dict, Any
from redis.exceptions import RedisError

from app.database import redis_manager
from app.models import User, UserCreate, UserUpdate
from app.config import settings

logger = logging.getLogger(__name__)


class UserService:
    """Service class for user management operations."""
    
    def __init__(self):
        """Initialize user service."""
        self.redis = redis_manager
        self.user_prefix = "user:"
        self.users_list_key = "users:list"
    
    async def create_user(self, user_data: UserCreate) -> User:
        """
        Create a new user.
        
        Args:
            user_data: User creation data
            
        Returns:
            Created user object
            
        Raises:
            ValueError: If user with email already exists
            RedisError: If Redis operation fails
        """
        try:
            # Check if user with email already exists
            existing_user = await self.get_user_by_email(user_data.email)
            if existing_user:
                raise ValueError(f"User with email {user_data.email} already exists")
            
            # Generate unique ID
            user_id = str(uuid.uuid4())
            
            # Create user object
            now = datetime.utcnow()
            user = User(
                id=user_id,
                name=user_data.name,
                email=user_data.email,
                age=user_data.age,
                role=user_data.role,
                created_at=now,
                updated_at=now
            )
            
            # Store user in Redis
            user_key = f"{self.user_prefix}{user_id}"
            user_json = user.model_dump_json()
            await self.redis.set(user_key, user_json, ttl=settings.cache_ttl)
            
            # Add to users list
            await self.redis.set(f"{self.users_list_key}:{user_id}", user_id)
            
            logger.info(f"Created user {user_id} with email {user_data.email}")
            return user
            
        except ValueError:
            raise
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            raise RedisError(f"Failed to create user: {e}")
    
    async def get_user(self, user_id: str) -> Optional[User]:
        """
        Get user by ID.
        
        Args:
            user_id: User ID
            
        Returns:
            User object if found, None otherwise
            
        Raises:
            RedisError: If Redis operation fails
        """
        try:
            user_key = f"{self.user_prefix}{user_id}"
            user_json = await self.redis.get(user_key)
            
            if not user_json:
                return None
            
            user_data = json.loads(user_json)
            return User(**user_data)
            
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing user data for {user_id}: {e}")
            raise RedisError(f"Invalid user data format: {e}")
        except Exception as e:
            logger.error(f"Error getting user {user_id}: {e}")
            raise RedisError(f"Failed to get user: {e}")
    
    async def get_user_by_email(self, email: str) -> Optional[User]:
        """
        Get user by email.
        
        Args:
            email: User email
            
        Returns:
            User object if found, None otherwise
            
        Raises:
            RedisError: If Redis operation fails
        """
        try:
            # Get all users and search by email
            users = await self.get_all_users()
            for user in users:
                if user.email == email:
                    return user
            return None
            
        except Exception as e:
            logger.error(f"Error getting user by email {email}: {e}")
            raise RedisError(f"Failed to get user by email: {e}")
    
    async def update_user(self, user_id: str, update_data: UserUpdate) -> Optional[User]:
        """
        Update user information.
        
        Args:
            user_id: User ID
            update_data: Update data
            
        Returns:
            Updated user object if found, None otherwise
            
        Raises:
            ValueError: If email already exists for another user
            RedisError: If Redis operation fails
        """
        try:
            # Get existing user
            user = await self.get_user(user_id)
            if not user:
                return None
            
            # Check email uniqueness if email is being updated
            if update_data.email and update_data.email != user.email:
                existing_user = await self.get_user_by_email(update_data.email)
                if existing_user and existing_user.id != user_id:
                    raise ValueError(f"User with email {update_data.email} already exists")
            
            # Update user data
            update_dict = update_data.model_dump(exclude_unset=True)
            updated_user_data = user.model_dump()
            updated_user_data.update(update_dict)
            updated_user_data['updated_at'] = datetime.utcnow()
            
            # Create updated user object
            updated_user = User(**updated_user_data)
            
            # Store updated user
            user_key = f"{self.user_prefix}{user_id}"
            user_json = updated_user.model_dump_json()
            await self.redis.set(user_key, user_json, ttl=settings.cache_ttl)
            
            logger.info(f"Updated user {user_id}")
            return updated_user
            
        except ValueError:
            raise
        except Exception as e:
            logger.error(f"Error updating user {user_id}: {e}")
            raise RedisError(f"Failed to update user: {e}")
    
    async def delete_user(self, user_id: str) -> bool:
        """
        Delete user.
        
        Args:
            user_id: User ID
            
        Returns:
            True if user was deleted, False if not found
            
        Raises:
            RedisError: If Redis operation fails
        """
        try:
            # Check if user exists
            user = await self.get_user(user_id)
            if not user:
                return False
            
            # Delete user data
            user_key = f"{self.user_prefix}{user_id}"
            await self.redis.delete(user_key)
            
            # Remove from users list
            await self.redis.delete(f"{self.users_list_key}:{user_id}")
            
            logger.info(f"Deleted user {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting user {user_id}: {e}")
            raise RedisError(f"Failed to delete user: {e}")
    
    async def get_all_users(self) -> List[User]:
        """
        Get all users.
        
        Returns:
            List of all users
            
        Raises:
            RedisError: If Redis operation fails
        """
        try:
            # Get all user IDs
            user_ids = await self.redis.get_all_keys(f"{self.users_list_key}:*")
            
            users = []
            for user_id_key in user_ids:
                user_id = await self.redis.get(user_id_key)
                if user_id:
                    user = await self.get_user(user_id)
                    if user:
                        users.append(user)
            
            return users
            
        except Exception as e:
            logger.error(f"Error getting all users: {e}")
            raise RedisError(f"Failed to get all users: {e}")
    
    async def get_users_paginated(self, page: int = 1, per_page: int = 10) -> Dict[str, Any]:
        """
        Get paginated users list.
        
        Args:
            page: Page number (1-based)
            per_page: Number of items per page
            
        Returns:
            Dictionary with users, total count, and pagination info
            
        Raises:
            RedisError: If Redis operation fails
        """
        try:
            all_users = await self.get_all_users()
            total = len(all_users)
            
            # Calculate pagination
            start = (page - 1) * per_page
            end = start + per_page
            users = all_users[start:end]
            
            return {
                'users': users,
                'total': total,
                'page': page,
                'per_page': per_page,
                'total_pages': (total + per_page - 1) // per_page
            }
            
        except Exception as e:
            logger.error(f"Error getting paginated users: {e}")
            raise RedisError(f"Failed to get paginated users: {e}")


# Global user service instance
user_service = UserService()

