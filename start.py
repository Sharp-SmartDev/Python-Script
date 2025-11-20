#!/usr/bin/env python3
"""
Startup script for the FastAPI Redis application.

This script provides an easy way to start the application
with proper configuration and error handling.
"""

import os
import sys
import subprocess
import signal
import time
from pathlib import Path


def check_requirements():
    """Check if all requirements are met."""
    print("🔍 Checking requirements...")
    
    # Check Python version
    if sys.version_info < (3, 12):
        print(f"❌ Python 3.12+ required, found {sys.version_info.major}.{sys.version_info.minor}")
        return False
    
    # Check if Redis is available
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        r.ping()
        print("✅ Redis connection successful")
    except Exception as e:
        print(f"⚠️ Redis connection failed: {e}")
        print("   Please make sure Redis is running on localhost:6379")
        return False
    
    # Check if dependencies are installed
    try:
        import fastapi
        import uvicorn
        import pydantic
        print("✅ All dependencies available")
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("   Please run: pip install -r requirements.txt")
        return False
    
    return True


def start_application():
    """Start the FastAPI application."""
    print("\n🚀 Starting FastAPI Redis Demo Application")
    print("=" * 50)
    
    # Set environment variables
    os.environ.setdefault("HOST", "0.0.0.0")
    os.environ.setdefault("PORT", "8000")
    os.environ.setdefault("DEBUG", "true")
    os.environ.setdefault("REDIS_HOST", "localhost")
    os.environ.setdefault("REDIS_PORT", "6379")
    
    # Application info
    print("📋 Application Information:")
    print(f"   Host: {os.environ.get('HOST', '0.0.0.0')}")
    print(f"   Port: {os.environ.get('PORT', '8000')}")
    print(f"   Debug: {os.environ.get('DEBUG', 'false')}")
    print(f"   Redis: {os.environ.get('REDIS_HOST', 'localhost')}:{os.environ.get('REDIS_PORT', '6379')}")
    
    print("\n🌐 Available endpoints:")
    print("   Application: http://localhost:8000")
    print("   API Docs: http://localhost:8000/docs")
    print("   ReDoc: http://localhost:8000/redoc")
    print("   Health: http://localhost:8000/health")
    
    print("\n📚 API Endpoints:")
    print("   POST   /users          - Create user")
    print("   GET    /users/{id}     - Get user")
    print("   PUT    /users/{id}     - Update user")
    print("   DELETE /users/{id}     - Delete user")
    print("   GET    /users          - List users")
    print("   GET    /health         - Health check")
    
    print("\n🛑 Press Ctrl+C to stop the application")
    print("=" * 50)
    
    try:
        # Start the application
        subprocess.run([
            sys.executable, "-m", "uvicorn",
            "app.main:app",
            "--host", os.environ.get("HOST", "0.0.0.0"),
            "--port", os.environ.get("PORT", "8000"),
            "--reload" if os.environ.get("DEBUG", "false").lower() == "true" else "--no-reload"
        ])
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"\n❌ Application failed to start: {e}")
        sys.exit(1)


def main():
    """Main startup function."""
    print("FastAPI Redis Demo - Startup Script")
    print("=" * 40)
    
    # Check if we're in the right directory
    if not Path("app").exists():
        print("❌ Please run this script from the project root directory")
        print("   The 'app' directory should be present")
        sys.exit(1)
    
    # Check requirements
    if not check_requirements():
        print("\n❌ Requirements check failed")
        print("   Please fix the issues above and try again")
        sys.exit(1)
    
    # Start the application
    start_application()


if __name__ == "__main__":
    main()

