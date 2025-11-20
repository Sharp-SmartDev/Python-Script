"""
Test cases for Pydantic models.

This module tests model validation, serialization,
and error handling.
"""

import pytest
from datetime import datetime
from pydantic import ValidationError

from app.models import UserCreate, UserUpdate, User, UserResponse, HealthResponse


class TestUserCreate:
    """Test cases for UserCreate model."""
    
    def test_valid_user_create(self):
        """Test creating a valid user."""
        user_data = {
            "name": "John Doe",
            "email": "john.doe@example.com",
            "age": 30,
            "role": "user"
        }
        user = UserCreate(**user_data)
        assert user.name == "John Doe"
        assert user.email == "john.doe@example.com"
        assert user.age == 30
        assert user.role == "user"
    
    def test_email_validation(self):
        """Test email validation."""
        # Valid email
        user_data = {
            "name": "John Doe",
            "email": "john.doe@example.com",
            "age": 30
        }
        user = UserCreate(**user_data)
        assert user.email == "john.doe@example.com"
        
        # Invalid email
        with pytest.raises(ValidationError):
            UserCreate(
                name="John Doe",
                email="invalid-email",
                age=30
            )
    
    def test_email_case_insensitive(self):
        """Test email case insensitivity."""
        user_data = {
            "name": "John Doe",
            "email": "JOHN.DOE@EXAMPLE.COM",
            "age": 30
        }
        user = UserCreate(**user_data)
        assert user.email == "john.doe@example.com"
    
    def test_role_validation(self):
        """Test role validation."""
        # Valid roles
        valid_roles = ["user", "admin", "moderator"]
        for role in valid_roles:
            user_data = {
                "name": "John Doe",
                "email": "john.doe@example.com",
                "age": 30,
                "role": role
            }
            user = UserCreate(**user_data)
            assert user.role == role
        
        # Invalid role
        with pytest.raises(ValidationError):
            UserCreate(
                name="John Doe",
                email="john.doe@example.com",
                age=30,
                role="invalid_role"
            )
    
    def test_age_validation(self):
        """Test age validation."""
        # Valid ages
        valid_ages = [0, 18, 50, 150]
        for age in valid_ages:
            user_data = {
                "name": "John Doe",
                "email": "john.doe@example.com",
                "age": age
            }
            user = UserCreate(**user_data)
            assert user.age == age
        
        # Invalid ages
        invalid_ages = [-1, 151]
        for age in invalid_ages:
            with pytest.raises(ValidationError):
                UserCreate(
                    name="John Doe",
                    email="john.doe@example.com",
                    age=age
                )
    
    def test_name_validation(self):
        """Test name validation."""
        # Valid names
        valid_names = ["John Doe", "A", "A" * 100]
        for name in valid_names:
            user_data = {
                "name": name,
                "email": "john.doe@example.com",
                "age": 30
            }
            user = UserCreate(**user_data)
            assert user.name == name
        
        # Invalid names
        invalid_names = ["", "A" * 101]
        for name in invalid_names:
            with pytest.raises(ValidationError):
                UserCreate(
                    name=name,
                    email="john.doe@example.com",
                    age=30
                )


class TestUserUpdate:
    """Test cases for UserUpdate model."""
    
    def test_partial_update(self):
        """Test partial user update."""
        update_data = {
            "name": "John Smith"
        }
        user_update = UserUpdate(**update_data)
        assert user_update.name == "John Smith"
        assert user_update.email is None
        assert user_update.age is None
        assert user_update.role is None
    
    def test_full_update(self):
        """Test full user update."""
        update_data = {
            "name": "John Smith",
            "email": "john.smith@example.com",
            "age": 31,
            "role": "admin"
        }
        user_update = UserUpdate(**update_data)
        assert user_update.name == "John Smith"
        assert user_update.email == "john.smith@example.com"
        assert user_update.age == 31
        assert user_update.role == "admin"
    
    def test_email_validation_update(self):
        """Test email validation in update."""
        # Valid email
        update_data = {
            "email": "john.smith@example.com"
        }
        user_update = UserUpdate(**update_data)
        assert user_update.email == "john.smith@example.com"
        
        # Invalid email
        with pytest.raises(ValidationError):
            UserUpdate(email="invalid-email")
    
    def test_empty_update(self):
        """Test empty update."""
        user_update = UserUpdate()
        assert user_update.name is None
        assert user_update.email is None
        assert user_update.age is None
        assert user_update.role is None


class TestUser:
    """Test cases for User model."""
    
    def test_user_creation(self):
        """Test user model creation."""
        now = datetime.utcnow()
        user_data = {
            "id": "test-id",
            "name": "John Doe",
            "email": "john.doe@example.com",
            "age": 30,
            "role": "user",
            "created_at": now,
            "updated_at": now
        }
        user = User(**user_data)
        assert user.id == "test-id"
        assert user.name == "John Doe"
        assert user.email == "john.doe@example.com"
        assert user.age == 30
        assert user.role == "user"
        assert user.created_at == now
        assert user.updated_at == now
    
    def test_user_serialization(self):
        """Test user model serialization."""
        now = datetime.utcnow()
        user_data = {
            "id": "test-id",
            "name": "John Doe",
            "email": "john.doe@example.com",
            "age": 30,
            "role": "user",
            "created_at": now,
            "updated_at": now
        }
        user = User(**user_data)
        user_dict = user.model_dump()
        
        assert user_dict["id"] == "test-id"
        assert user_dict["name"] == "John Doe"
        assert user_dict["email"] == "john.doe@example.com"
        assert user_dict["age"] == 30
        assert user_dict["role"] == "user"
        assert user_dict["created_at"] == now.isoformat()
        assert user_dict["updated_at"] == now.isoformat()


class TestUserResponse:
    """Test cases for UserResponse model."""
    
    def test_success_response(self):
        """Test successful response."""
        now = datetime.utcnow()
        user = User(
            id="test-id",
            name="John Doe",
            email="john.doe@example.com",
            age=30,
            role="user",
            created_at=now,
            updated_at=now
        )
        
        response = UserResponse(
            success=True,
            message="User created successfully",
            data=user
        )
        
        assert response.success is True
        assert response.message == "User created successfully"
        assert response.data == user
        assert response.errors is None
    
    def test_error_response(self):
        """Test error response."""
        response = UserResponse(
            success=False,
            message="User not found",
            errors=["User with ID test-id not found"]
        )
        
        assert response.success is False
        assert response.message == "User not found"
        assert response.data is None
        assert response.errors == ["User with ID test-id not found"]


class TestHealthResponse:
    """Test cases for HealthResponse model."""
    
    def test_health_response(self):
        """Test health response creation."""
        now = datetime.utcnow()
        response = HealthResponse(
            status="healthy",
            timestamp=now,
            redis_connected=True,
            version="1.0.0"
        )
        
        assert response.status == "healthy"
        assert response.timestamp == now
        assert response.redis_connected is True
        assert response.version == "1.0.0"

