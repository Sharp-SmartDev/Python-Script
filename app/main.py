"""
FastAPI main application module.

This module contains the FastAPI application with proper routing,
error handling, middleware, and documentation.
"""

import logging
from contextlib import asynccontextmanager
from datetime import datetime
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Depends, Query, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from redis.exceptions import RedisError

from app.config import settings
from app.database import redis_manager
from app.models import (
    User, UserCreate, UserUpdate, UserResponse, UsersListResponse,
    HealthResponse, ErrorResponse
)
from app.services import user_service

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for startup and shutdown events."""
    # Startup
    logger.info("Starting FastAPI Redis Demo application...")
    try:
        await redis_manager.connect()
        logger.info("Application startup completed successfully")
    except Exception as e:
        logger.error(f"Failed to start application: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down application...")
    try:
        await redis_manager.disconnect()
        logger.info("Application shutdown completed")
    except Exception as e:
        logger.error(f"Error during shutdown: {e}")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    description="A demonstration FastAPI application with Redis integration",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception handlers
@app.exception_handler(RedisError)
async def redis_error_handler(request, exc: RedisError):
    """Handle Redis errors."""
    logger.error(f"Redis error: {exc}")
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content=ErrorResponse(
            message="Database service unavailable",
            error_code="REDIS_ERROR",
            details={"error": str(exc)}
        ).model_dump()
    )


@app.exception_handler(ValueError)
async def value_error_handler(request, exc: ValueError):
    """Handle validation errors."""
    logger.error(f"Validation error: {exc}")
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=ErrorResponse(
            message=str(exc),
            error_code="VALIDATION_ERROR"
        ).model_dump()
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc: Exception):
    """Handle general exceptions."""
    logger.error(f"Unexpected error: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=ErrorResponse(
            message="Internal server error",
            error_code="INTERNAL_ERROR"
        ).model_dump()
    )


# Health check endpoint
@app.get(
    "/health",
    response_model=HealthResponse,
    summary="Health Check",
    description="Check application and Redis connection health"
)
async def health_check():
    """Check application health."""
    redis_connected = await redis_manager.health_check()
    
    return HealthResponse(
        status="healthy" if redis_connected else "unhealthy",
        timestamp=datetime.utcnow(),
        redis_connected=redis_connected,
        version="1.0.0"
    )


# User endpoints
@app.post(
    "/users",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create User",
    description="Create a new user"
)
async def create_user(user_data: UserCreate):
    """Create a new user."""
    try:
        user = await user_service.create_user(user_data)
        return UserResponse(
            success=True,
            message="User created successfully",
            data=user
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except RedisError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database service unavailable"
        )


@app.get(
    "/users/{user_id}",
    response_model=UserResponse,
    summary="Get User",
    description="Get user by ID"
)
async def get_user(user_id: str):
    """Get user by ID."""
    try:
        user = await user_service.get_user(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        return UserResponse(
            success=True,
            message="User retrieved successfully",
            data=user
        )
    except HTTPException:
        raise
    except RedisError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database service unavailable"
        )


@app.put(
    "/users/{user_id}",
    response_model=UserResponse,
    summary="Update User",
    description="Update user information"
)
async def update_user(user_id: str, update_data: UserUpdate):
    """Update user information."""
    try:
        user = await user_service.update_user(user_id, update_data)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        return UserResponse(
            success=True,
            message="User updated successfully",
            data=user
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except HTTPException:
        raise
    except RedisError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database service unavailable"
        )


@app.delete(
    "/users/{user_id}",
    response_model=UserResponse,
    summary="Delete User",
    description="Delete user"
)
async def delete_user(user_id: str):
    """Delete user."""
    try:
        deleted = await user_service.delete_user(user_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        return UserResponse(
            success=True,
            message="User deleted successfully"
        )
    except HTTPException:
        raise
    except RedisError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database service unavailable"
        )


@app.get(
    "/users",
    response_model=UsersListResponse,
    summary="List Users",
    description="Get paginated list of users"
)
async def list_users(
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(10, ge=1, le=100, description="Items per page")
):
    """Get paginated list of users."""
    try:
        result = await user_service.get_users_paginated(page, per_page)
        
        return UsersListResponse(
            success=True,
            message="Users retrieved successfully",
            data=result['users'],
            total=result['total'],
            page=result['page'],
            per_page=result['per_page']
        )
    except RedisError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database service unavailable"
        )


# Root endpoint
@app.get(
    "/",
    summary="Root",
    description="Application root endpoint"
)
async def root():
    """Root endpoint."""
    return {
        "message": "FastAPI Redis Demo Application",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
