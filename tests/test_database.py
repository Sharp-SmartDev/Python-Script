"""
Test cases for database operations.

This module tests Redis connection management,
data operations, and error handling.
"""

import pytest
import json
from unittest.mock import AsyncMock, patch
from redis.exceptions import RedisError, ConnectionError, TimeoutError

from app.database import RedisManager
from app.config import settings


class TestRedisManager:
    """Test cases for RedisManager."""
    
    @pytest.fixture
    def redis_manager(self):
        """Create RedisManager instance for testing."""
        return RedisManager()
    
    @pytest.mark.asyncio
    async def test_connect_success(self, redis_manager):
        """Test successful Redis connection."""
        with patch('redis.asyncio.Redis') as mock_redis_class, \
             patch('redis.asyncio.ConnectionPool') as mock_pool_class:
            
            # Mock Redis client
            mock_redis = AsyncMock()
            mock_redis.ping.return_value = True
            mock_redis_class.return_value = mock_redis
            
            # Mock connection pool
            mock_pool = AsyncMock()
            mock_pool_class.return_value = mock_pool
            
            await redis_manager.connect()
            
            assert redis_manager._redis is not None
            assert redis_manager._connection_pool is not None
            mock_redis.ping.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_connect_connection_error(self, redis_manager):
        """Test Redis connection with connection error."""
        with patch('redis.asyncio.Redis') as mock_redis_class:
            mock_redis = AsyncMock()
            mock_redis.ping.side_effect = ConnectionError("Connection failed")
            mock_redis_class.return_value = mock_redis
            
            with pytest.raises(RedisError, match="Redis connection failed"):
                await redis_manager.connect()
    
    @pytest.mark.asyncio
    async def test_connect_timeout_error(self, redis_manager):
        """Test Redis connection with timeout error."""
        with patch('redis.asyncio.Redis') as mock_redis_class:
            mock_redis = AsyncMock()
            mock_redis.ping.side_effect = TimeoutError("Timeout")
            mock_redis_class.return_value = mock_redis
            
            with pytest.raises(RedisError, match="Redis connection failed"):
                await redis_manager.connect()
    
    @pytest.mark.asyncio
    async def test_disconnect_success(self, redis_manager):
        """Test successful Redis disconnection."""
        # Mock Redis client and connection pool
        mock_redis = AsyncMock()
        mock_pool = AsyncMock()
        redis_manager._redis = mock_redis
        redis_manager._connection_pool = mock_pool
        
        await redis_manager.disconnect()
        
        mock_redis.close.assert_called_once()
        mock_pool.disconnect.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_disconnect_error(self, redis_manager):
        """Test Redis disconnection with error."""
        mock_redis = AsyncMock()
        mock_redis.close.side_effect = Exception("Close error")
        redis_manager._redis = mock_redis
        
        # Should not raise exception
        await redis_manager.disconnect()
    
    @pytest.mark.asyncio
    async def test_health_check_success(self, redis_manager):
        """Test successful health check."""
        mock_redis = AsyncMock()
        mock_redis.ping.return_value = True
        redis_manager._redis = mock_redis
        
        result = await redis_manager.health_check()
        
        assert result is True
        mock_redis.ping.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_health_check_no_connection(self, redis_manager):
        """Test health check with no connection."""
        redis_manager._redis = None
        
        result = await redis_manager.health_check()
        
        assert result is False
    
    @pytest.mark.asyncio
    async def test_health_check_error(self, redis_manager):
        """Test health check with error."""
        mock_redis = AsyncMock()
        mock_redis.ping.side_effect = Exception("Ping failed")
        redis_manager._redis = mock_redis
        
        result = await redis_manager.health_check()
        
        assert result is False
    
    @pytest.mark.asyncio
    async def test_get_success(self, redis_manager):
        """Test successful get operation."""
        mock_redis = AsyncMock()
        mock_redis.get.return_value = "test_value"
        redis_manager._redis = mock_redis
        
        result = await redis_manager.get("test_key")
        
        assert result == "test_value"
        mock_redis.get.assert_called_once_with("test_key")
    
    @pytest.mark.asyncio
    async def test_get_no_connection(self, redis_manager):
        """Test get operation with no connection."""
        redis_manager._redis = None
        
        with pytest.raises(RedisError, match="Redis not connected"):
            await redis_manager.get("test_key")
    
    @pytest.mark.asyncio
    async def test_get_error(self, redis_manager):
        """Test get operation with error."""
        mock_redis = AsyncMock()
        mock_redis.get.side_effect = Exception("Get failed")
        redis_manager._redis = mock_redis
        
        with pytest.raises(RedisError, match="Failed to get key"):
            await redis_manager.get("test_key")
    
    @pytest.mark.asyncio
    async def test_set_success(self, redis_manager):
        """Test successful set operation."""
        mock_redis = AsyncMock()
        mock_redis.set.return_value = True
        redis_manager._redis = mock_redis
        
        result = await redis_manager.set("test_key", "test_value")
        
        assert result is True
        mock_redis.set.assert_called_once_with("test_key", "test_value")
    
    @pytest.mark.asyncio
    async def test_set_with_ttl(self, redis_manager):
        """Test set operation with TTL."""
        mock_redis = AsyncMock()
        mock_redis.setex.return_value = True
        redis_manager._redis = mock_redis
        
        result = await redis_manager.set("test_key", "test_value", ttl=3600)
        
        assert result is True
        mock_redis.setex.assert_called_once_with("test_key", 3600, "test_value")
    
    @pytest.mark.asyncio
    async def test_set_no_connection(self, redis_manager):
        """Test set operation with no connection."""
        redis_manager._redis = None
        
        with pytest.raises(RedisError, match="Redis not connected"):
            await redis_manager.set("test_key", "test_value")
    
    @pytest.mark.asyncio
    async def test_set_error(self, redis_manager):
        """Test set operation with error."""
        mock_redis = AsyncMock()
        mock_redis.set.side_effect = Exception("Set failed")
        redis_manager._redis = mock_redis
        
        with pytest.raises(RedisError, match="Failed to set key"):
            await redis_manager.set("test_key", "test_value")
    
    @pytest.mark.asyncio
    async def test_delete_success(self, redis_manager):
        """Test successful delete operation."""
        mock_redis = AsyncMock()
        mock_redis.delete.return_value = 1
        redis_manager._redis = mock_redis
        
        result = await redis_manager.delete("test_key")
        
        assert result is True
        mock_redis.delete.assert_called_once_with("test_key")
    
    @pytest.mark.asyncio
    async def test_delete_key_not_found(self, redis_manager):
        """Test delete operation when key doesn't exist."""
        mock_redis = AsyncMock()
        mock_redis.delete.return_value = 0
        redis_manager._redis = mock_redis
        
        result = await redis_manager.delete("test_key")
        
        assert result is False
    
    @pytest.mark.asyncio
    async def test_delete_no_connection(self, redis_manager):
        """Test delete operation with no connection."""
        redis_manager._redis = None
        
        with pytest.raises(RedisError, match="Redis not connected"):
            await redis_manager.delete("test_key")
    
    @pytest.mark.asyncio
    async def test_delete_error(self, redis_manager):
        """Test delete operation with error."""
        mock_redis = AsyncMock()
        mock_redis.delete.side_effect = Exception("Delete failed")
        redis_manager._redis = mock_redis
        
        with pytest.raises(RedisError, match="Failed to delete key"):
            await redis_manager.delete("test_key")
    
    @pytest.mark.asyncio
    async def test_exists_success(self, redis_manager):
        """Test successful exists operation."""
        mock_redis = AsyncMock()
        mock_redis.exists.return_value = 1
        redis_manager._redis = mock_redis
        
        result = await redis_manager.exists("test_key")
        
        assert result is True
        mock_redis.exists.assert_called_once_with("test_key")
    
    @pytest.mark.asyncio
    async def test_exists_key_not_found(self, redis_manager):
        """Test exists operation when key doesn't exist."""
        mock_redis = AsyncMock()
        mock_redis.exists.return_value = 0
        redis_manager._redis = mock_redis
        
        result = await redis_manager.exists("test_key")
        
        assert result is False
    
    @pytest.mark.asyncio
    async def test_exists_no_connection(self, redis_manager):
        """Test exists operation with no connection."""
        redis_manager._redis = None
        
        with pytest.raises(RedisError, match="Redis not connected"):
            await redis_manager.exists("test_key")
    
    @pytest.mark.asyncio
    async def test_exists_error(self, redis_manager):
        """Test exists operation with error."""
        mock_redis = AsyncMock()
        mock_redis.exists.side_effect = Exception("Exists failed")
        redis_manager._redis = mock_redis
        
        with pytest.raises(RedisError, match="Failed to check key"):
            await redis_manager.exists("test_key")
    
    @pytest.mark.asyncio
    async def test_get_all_keys_success(self, redis_manager):
        """Test successful get_all_keys operation."""
        mock_redis = AsyncMock()
        mock_redis.keys.return_value = ["key1", "key2", "key3"]
        redis_manager._redis = mock_redis
        
        result = await redis_manager.get_all_keys("test:*")
        
        assert result == ["key1", "key2", "key3"]
        mock_redis.keys.assert_called_once_with("test:*")
    
    @pytest.mark.asyncio
    async def test_get_all_keys_no_connection(self, redis_manager):
        """Test get_all_keys operation with no connection."""
        redis_manager._redis = None
        
        with pytest.raises(RedisError, match="Redis not connected"):
            await redis_manager.get_all_keys()
    
    @pytest.mark.asyncio
    async def test_get_all_keys_error(self, redis_manager):
        """Test get_all_keys operation with error."""
        mock_redis = AsyncMock()
        mock_redis.keys.side_effect = Exception("Keys failed")
        redis_manager._redis = mock_redis
        
        with pytest.raises(RedisError, match="Failed to get keys"):
            await redis_manager.get_all_keys()

