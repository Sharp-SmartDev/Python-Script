"""
Test cases for FastAPI endpoints.

This module tests API endpoints, request/response handling,
and error scenarios.
"""

import pytest
import json
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from httpx import AsyncClient

from app.main import app
from app.models import User, UserCreate, UserUpdate


class TestHealthEndpoint:
    """Test cases for health check endpoint."""
    
    def test_health_check_success(self, client):
        """Test successful health check."""
        with patch('app.database.redis_manager.health_check') as mock_health:
            mock_health.return_value = True
            
            response = client.get("/health")
            
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "healthy"
            assert data["redis_connected"] is True
            assert "timestamp" in data
            assert data["version"] == "1.0.0"
    
    def test_health_check_redis_down(self, client):
        """Test health check when Redis is down."""
        with patch('app.database.redis_manager.health_check') as mock_health:
            mock_health.return_value = False
            
            response = client.get("/health")
            
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "unhealthy"
            assert data["redis_connected"] is False


class TestUserEndpoints:
    """Test cases for user endpoints."""
    
    def test_create_user_success(self, client, sample_user_data):
        """Test successful user creation."""
        with patch('app.services.user_service.create_user') as mock_create:
            from datetime import datetime
            mock_user = User(
                id="test-id",
                name=sample_user_data["name"],
                email=sample_user_data["email"],
                age=sample_user_data["age"],
                role=sample_user_data["role"],
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            mock_create.return_value = mock_user
            
            response = client.post("/users", json=sample_user_data)
            
            assert response.status_code == 201
            data = response.json()
            assert data["success"] is True
            assert data["message"] == "User created successfully"
            assert data["data"]["id"] == "test-id"
            assert data["data"]["name"] == sample_user_data["name"]
    
    def test_create_user_validation_error(self, client):
        """Test user creation with validation error."""
        invalid_data = {
            "name": "",  # Invalid: empty name
            "email": "invalid-email",  # Invalid: no @ symbol
            "age": -1,  # Invalid: negative age
            "role": "invalid_role"  # Invalid: not in allowed roles
        }
        
        response = client.post("/users", json=invalid_data)
        
        assert response.status_code == 422  # Validation error
    
    def test_create_user_duplicate_email(self, client, sample_user_data):
        """Test user creation with duplicate email."""
        with patch('app.services.user_service.create_user') as mock_create:
            mock_create.side_effect = ValueError("User with email john.doe@example.com already exists")
            
            response = client.post("/users", json=sample_user_data)
            
            assert response.status_code == 400
            data = response.json()
            assert "already exists" in data["detail"]
    
    def test_create_user_redis_error(self, client, sample_user_data):
        """Test user creation with Redis error."""
        with patch('app.services.user_service.create_user') as mock_create:
            from redis.exceptions import RedisError
            mock_create.side_effect = RedisError("Redis connection failed")
            
            response = client.post("/users", json=sample_user_data)
            
            assert response.status_code == 503
            data = response.json()
            assert "Database service unavailable" in data["detail"]
    
    def test_get_user_success(self, client):
        """Test successful user retrieval."""
        with patch('app.services.user_service.get_user') as mock_get:
            from datetime import datetime
            mock_user = User(
                id="test-id",
                name="John Doe",
                email="john.doe@example.com",
                age=30,
                role="user",
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            mock_get.return_value = mock_user
            
            response = client.get("/users/test-id")
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["message"] == "User retrieved successfully"
            assert data["data"]["id"] == "test-id"
    
    def test_get_user_not_found(self, client):
        """Test user retrieval when user doesn't exist."""
        with patch('app.services.user_service.get_user') as mock_get:
            mock_get.return_value = None
            
            response = client.get("/users/non-existent-id")
            
            assert response.status_code == 404
            data = response.json()
            assert "User not found" in data["detail"]
    
    def test_update_user_success(self, client):
        """Test successful user update."""
        update_data = {"name": "John Smith", "age": 31}
        
        with patch('app.services.user_service.update_user') as mock_update:
            from datetime import datetime
            mock_user = User(
                id="test-id",
                name="John Smith",
                email="john.doe@example.com",
                age=31,
                role="user",
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            mock_update.return_value = mock_user
            
            response = client.put("/users/test-id", json=update_data)
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["message"] == "User updated successfully"
            assert data["data"]["name"] == "John Smith"
            assert data["data"]["age"] == 31
    
    def test_update_user_not_found(self, client):
        """Test user update when user doesn't exist."""
        update_data = {"name": "John Smith"}
        
        with patch('app.services.user_service.update_user') as mock_update:
            mock_update.return_value = None
            
            response = client.put("/users/non-existent-id", json=update_data)
            
            assert response.status_code == 404
            data = response.json()
            assert "User not found" in data["detail"]
    
    def test_update_user_email_conflict(self, client):
        """Test user update with email conflict."""
        update_data = {"email": "existing@example.com"}
        
        with patch('app.services.user_service.update_user') as mock_update:
            mock_update.side_effect = ValueError("User with email existing@example.com already exists")
            
            response = client.put("/users/test-id", json=update_data)
            
            assert response.status_code == 400
            data = response.json()
            assert "already exists" in data["detail"]
    
    def test_delete_user_success(self, client):
        """Test successful user deletion."""
        with patch('app.services.user_service.delete_user') as mock_delete:
            mock_delete.return_value = True
            
            response = client.delete("/users/test-id")
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["message"] == "User deleted successfully"
    
    def test_delete_user_not_found(self, client):
        """Test user deletion when user doesn't exist."""
        with patch('app.services.user_service.delete_user') as mock_delete:
            mock_delete.return_value = False
            
            response = client.delete("/users/non-existent-id")
            
            assert response.status_code == 404
            data = response.json()
            assert "User not found" in data["detail"]
    
    def test_list_users_success(self, client):
        """Test successful users listing."""
        with patch('app.services.user_service.get_users_paginated') as mock_list:
            from datetime import datetime
            mock_users = [
                User(
                    id="user-1",
                    name="User 1",
                    email="user1@example.com",
                    age=25,
                    role="user",
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow()
                ),
                User(
                    id="user-2",
                    name="User 2",
                    email="user2@example.com",
                    age=30,
                    role="admin",
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow()
                )
            ]
            mock_list.return_value = {
                'users': mock_users,
                'total': 2,
                'page': 1,
                'per_page': 10,
                'total_pages': 1
            }
            
            response = client.get("/users")
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["message"] == "Users retrieved successfully"
            assert len(data["data"]) == 2
            assert data["total"] == 2
            assert data["page"] == 1
            assert data["per_page"] == 10
    
    def test_list_users_pagination(self, client):
        """Test users listing with pagination."""
        with patch('app.services.user_service.get_users_paginated') as mock_list:
            mock_list.return_value = {
                'users': [],
                'total': 25,
                'page': 2,
                'per_page': 10,
                'total_pages': 3
            }
            
            response = client.get("/users?page=2&per_page=10")
            
            assert response.status_code == 200
            data = response.json()
            assert data["page"] == 2
            assert data["per_page"] == 10
            assert data["total"] == 25
    
    def test_list_users_invalid_pagination(self, client):
        """Test users listing with invalid pagination parameters."""
        # Test negative page
        response = client.get("/users?page=-1")
        assert response.status_code == 422
        
        # Test zero per_page
        response = client.get("/users?per_page=0")
        assert response.status_code == 422
        
        # Test too large per_page
        response = client.get("/users?per_page=101")
        assert response.status_code == 422


class TestRootEndpoint:
    """Test cases for root endpoint."""
    
    def test_root_endpoint(self, client):
        """Test root endpoint."""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "FastAPI Redis Demo Application"
        assert data["version"] == "1.0.0"
        assert data["docs"] == "/docs"
        assert data["health"] == "/health"


class TestErrorHandling:
    """Test cases for error handling."""
    
    def test_redis_error_handling(self, client, sample_user_data):
        """Test Redis error handling."""
        with patch('app.services.user_service.create_user') as mock_create:
            from redis.exceptions import RedisError
            mock_create.side_effect = RedisError("Redis connection failed")
            
            response = client.post("/users", json=sample_user_data)
            
            assert response.status_code == 503
            data = response.json()
            assert data["success"] is False
            assert data["error_code"] == "REDIS_ERROR"
            assert "Database service unavailable" in data["message"]
    
    def test_validation_error_handling(self, client):
        """Test validation error handling."""
        with patch('app.services.user_service.create_user') as mock_create:
            mock_create.side_effect = ValueError("Invalid user data")
            
            response = client.post("/users", json={"name": "Test"})
            
            assert response.status_code == 400
            data = response.json()
            assert data["success"] is False
            assert data["error_code"] == "VALIDATION_ERROR"
            assert "Invalid user data" in data["message"]
    
    def test_internal_error_handling(self, client, sample_user_data):
        """Test internal error handling."""
        with patch('app.services.user_service.create_user') as mock_create:
            mock_create.side_effect = Exception("Unexpected error")
            
            response = client.post("/users", json=sample_user_data)
            
            assert response.status_code == 500
            data = response.json()
            assert data["success"] is False
            assert data["error_code"] == "INTERNAL_ERROR"
            assert "Internal server error" in data["message"]

