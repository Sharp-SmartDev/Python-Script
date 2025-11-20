"""
Redis database connection and management.

This module provides Redis connection handling with proper error management,
connection pooling, and health checks.
"""

import asyncio
import logging
from typing import Optional, Any, Dict
import redis.asyncio as redis
from redis.exceptions import RedisError, ConnectionError, TimeoutError

from app.config import settings

logger = logging.getLogger(__name__)


class RedisManager:
    """Redis connection manager with async support and error handling."""
    
    def __init__(self):
        """Initialize Redis manager."""
        self._redis: Optional[redis.Redis] = None
        self._connection_pool: Optional[redis.ConnectionPool] = None
    
    async def connect(self) -> None:
        """
        Establish Redis connection with connection pooling.
        
        Raises:
            RedisError: If connection fails
        """
        try:
            # Create connection pool
            self._connection_pool = redis.ConnectionPool(
                host=settings.redis_host,
                port=settings.redis_port,
                db=settings.redis_db,
                password=settings.redis_password,
                decode_responses=True,
                max_connections=20,
                retry_on_timeout=True
            )
            
            # Create Redis client
            self._redis = redis.Redis(connection_pool=self._connection_pool)
            
            # Test connection
            await self._redis.ping()
            logger.info("Successfully connected to Redis")
            
        except (ConnectionError, TimeoutError) as e:
            logger.error(f"Failed to connect to Redis: {e}")
            raise RedisError(f"Redis connection failed: {e}")
        except Exception as e:
            logger.error(f"Unexpected error connecting to Redis: {e}")
            raise RedisError(f"Unexpected Redis error: {e}")
    
    async def disconnect(self) -> None:
        """Close Redis connection and cleanup resources."""
        try:
            if self._redis:
                await self._redis.close()
            if self._connection_pool:
                await self._connection_pool.disconnect()
            logger.info("Redis connection closed")
        except Exception as e:
            logger.error(f"Error closing Redis connection: {e}")
    
    async def health_check(self) -> bool:
        """
        Check Redis connection health.
        
        Returns:
            bool: True if Redis is healthy, False otherwise
        """
        try:
            if not self._redis:
                return False
            await self._redis.ping()
            return True
        except Exception as e:
            logger.error(f"Redis health check failed: {e}")
            return False
    
    async def get(self, key: str) -> Optional[str]:
        """
        Get value from Redis.
        
        Args:
            key: Redis key
            
        Returns:
            Value if exists, None otherwise
            
        Raises:
            RedisError: If operation fails
        """
        try:
            if not self._redis:
                raise RedisError("Redis not connected")
            return await self._redis.get(key)
        except Exception as e:
            logger.error(f"Error getting key {key}: {e}")
            raise RedisError(f"Failed to get key {key}: {e}")
    
    async def set(self, key: str, value: str, ttl: Optional[int] = None) -> bool:
        """
        Set value in Redis.
        
        Args:
            key: Redis key
            value: Value to store
            ttl: Time to live in seconds
            
        Returns:
            True if successful
            
        Raises:
            RedisError: If operation fails
        """
        try:
            if not self._redis:
                raise RedisError("Redis not connected")
            
            if ttl:
                await self._redis.setex(key, ttl, value)
            else:
                await self._redis.set(key, value)
            
            return True
        except Exception as e:
            logger.error(f"Error setting key {key}: {e}")
            raise RedisError(f"Failed to set key {key}: {e}")
    
    async def delete(self, key: str) -> bool:
        """
        Delete key from Redis.
        
        Args:
            key: Redis key
            
        Returns:
            True if key was deleted
            
        Raises:
            RedisError: If operation fails
        """
        try:
            if not self._redis:
                raise RedisError("Redis not connected")
            
            result = await self._redis.delete(key)
            return bool(result)
        except Exception as e:
            logger.error(f"Error deleting key {key}: {e}")
            raise RedisError(f"Failed to delete key {key}: {e}")
    
    async def exists(self, key: str) -> bool:
        """
        Check if key exists in Redis.
        
        Args:
            key: Redis key
            
        Returns:
            True if key exists
            
        Raises:
            RedisError: If operation fails
        """
        try:
            if not self._redis:
                raise RedisError("Redis not connected")
            
            result = await self._redis.exists(key)
            return bool(result)
        except Exception as e:
            logger.error(f"Error checking key {key}: {e}")
            raise RedisError(f"Failed to check key {key}: {e}")
    
    async def get_all_keys(self, pattern: str = "*") -> list[str]:
        """
        Get all keys matching pattern.
        
        Args:
            pattern: Key pattern (default: all keys)
            
        Returns:
            List of matching keys
            
        Raises:
            RedisError: If operation fails
        """
        try:
            if not self._redis:
                raise RedisError("Redis not connected")
            
            keys = await self._redis.keys(pattern)
            return keys
        except Exception as e:
            logger.error(f"Error getting keys with pattern {pattern}: {e}")
            raise RedisError(f"Failed to get keys: {e}")


# Global Redis manager instance
redis_manager = RedisManager()

