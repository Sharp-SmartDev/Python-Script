#!/usr/bin/env python3
"""
Test runner script for the FastAPI Redis application.

This script runs all tests and provides a summary of results.
"""

import subprocess
import sys
import os
from pathlib import Path


def run_command(command: str, description: str) -> bool:
    """Run a command and return success status."""
    print(f"\n🔧 {description}")
    print(f"Running: {command}")
    print("-" * 50)
    
    try:
        result = subprocess.run(
            command,
            shell=True,
            check=True,
            capture_output=True,
            text=True
        )
        print("✅ Success!")
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print("❌ Failed!")
        if e.stdout:
            print("STDOUT:", e.stdout)
        if e.stderr:
            print("STDERR:", e.stderr)
        return False


def main():
    """Main test runner function."""
    print("🧪 FastAPI Redis Demo - Test Runner")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not Path("app").exists() or not Path("tests").exists():
        print("❌ Please run this script from the project root directory")
        sys.exit(1)
    
    # Check Python version
    python_version = sys.version_info
    if python_version < (3, 12):
        print(f"❌ Python 3.12+ required, found {python_version.major}.{python_version.minor}")
        sys.exit(1)
    
    print(f"✅ Python version: {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    # Install dependencies
    if not run_command("pip install -r requirements.txt", "Installing dependencies"):
        print("❌ Failed to install dependencies")
        sys.exit(1)
    
    # Run linting
    print("\n🔍 Running code quality checks...")
    lint_commands = [
        ("python -m flake8 app tests --max-line-length=100", "Flake8 linting"),
        ("python -m isort app tests --check-only", "Import sorting check"),
        ("python -m black app tests --check", "Code formatting check")
    ]
    
    lint_success = True
    for command, description in lint_commands:
        if not run_command(command, description):
            print(f"⚠️ {description} failed (this is optional)")
            lint_success = False
    
    # Run tests
    test_commands = [
        ("python -m pytest tests/ -v", "Running all tests"),
        ("python -m pytest tests/test_models.py -v", "Model tests"),
        ("python -m pytest tests/test_services.py -v", "Service tests"),
        ("python -m pytest tests/test_api.py -v", "API tests"),
        ("python -m pytest tests/test_database.py -v", "Database tests")
    ]
    
    test_success = True
    for command, description in test_commands:
        if not run_command(command, description):
            test_success = False
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Summary")
    print("=" * 50)
    
    if test_success:
        print("✅ All tests passed!")
    else:
        print("❌ Some tests failed!")
    
    if lint_success:
        print("✅ Code quality checks passed!")
    else:
        print("⚠️ Some code quality checks failed (optional)")
    
    print("\n🚀 To run the application:")
    print("   uvicorn app.main:app --reload")
    print("\n📚 To view API documentation:")
    print("   http://localhost:8000/docs")
    print("\n🧪 To run the demo script:")
    print("   python demo.py")
    
    if not test_success:
        sys.exit(1)


if __name__ == "__main__":
    main()

