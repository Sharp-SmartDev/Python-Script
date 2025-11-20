#!/usr/bin/env python3
"""
Demo script for FastAPI Redis application.

This script demonstrates how to use the application
by making HTTP requests to the API endpoints.
"""

import asyncio
import json
import httpx
from typing import Dict, Any


class APIDemo:
    """Demo class for testing the FastAPI application."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """Initialize demo with base URL."""
        self.base_url = base_url
        self.client = httpx.AsyncClient()
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
    
    async def health_check(self) -> Dict[str, Any]:
        """Check application health."""
        print("🔍 Checking application health...")
        response = await self.client.get(f"{self.base_url}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.json()
    
    async def create_user(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new user."""
        print(f"\n👤 Creating user: {user_data['name']}")
        response = await self.client.post(f"{self.base_url}/users", json=user_data)
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.json()
    
    async def get_user(self, user_id: str) -> Dict[str, Any]:
        """Get user by ID."""
        print(f"\n🔍 Getting user: {user_id}")
        response = await self.client.get(f"{self.base_url}/users/{user_id}")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.json()
    
    async def update_user(self, user_id: str, update_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update user information."""
        print(f"\n✏️ Updating user: {user_id}")
        response = await self.client.put(f"{self.base_url}/users/{user_id}", json=update_data)
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.json()
    
    async def list_users(self, page: int = 1, per_page: int = 10) -> Dict[str, Any]:
        """List users with pagination."""
        print(f"\n📋 Listing users (page {page}, per_page {per_page})")
        response = await self.client.get(f"{self.base_url}/users?page={page}&per_page={per_page}")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.json()
    
    async def delete_user(self, user_id: str) -> Dict[str, Any]:
        """Delete user."""
        print(f"\n🗑️ Deleting user: {user_id}")
        response = await self.client.delete(f"{self.base_url}/users/{user_id}")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.json()
    
    async def run_demo(self):
        """Run the complete demo."""
        print("🚀 Starting FastAPI Redis Demo")
        print("=" * 50)
        
        try:
            # Health check
            health = await self.health_check()
            if health.get("status") != "healthy":
                print("❌ Application is not healthy. Please check Redis connection.")
                return
            
            # Create users
            users = []
            user_data_list = [
                {
                    "name": "John Doe",
                    "email": "john.doe@example.com",
                    "age": 30,
                    "role": "user"
                },
                {
                    "name": "Jane Smith",
                    "email": "jane.smith@example.com",
                    "age": 25,
                    "role": "admin"
                },
                {
                    "name": "Bob Johnson",
                    "email": "bob.johnson@example.com",
                    "age": 35,
                    "role": "moderator"
                }
            ]
            
            for user_data in user_data_list:
                result = await self.create_user(user_data)
                if result.get("success") and result.get("data"):
                    users.append(result["data"])
            
            # List all users
            await self.list_users()
            
            # Update a user
            if users:
                user_id = users[0]["id"]
                update_data = {
                    "name": "John Updated",
                    "age": 31
                }
                await self.update_user(user_id, update_data)
                
                # Get updated user
                await self.get_user(user_id)
            
            # Delete a user
            if len(users) > 1:
                user_id = users[1]["id"]
                await self.delete_user(user_id)
                
                # Try to get deleted user (should fail)
                await self.get_user(user_id)
            
            # List users again
            await self.list_users()
            
            print("\n✅ Demo completed successfully!")
            
        except Exception as e:
            print(f"❌ Demo failed: {e}")
        finally:
            await self.close()


async def main():
    """Main demo function."""
    demo = APIDemo()
    await demo.run_demo()


if __name__ == "__main__":
    print("FastAPI Redis Demo Script")
    print("Make sure the application is running on http://localhost:8000")
    print("Start the application with: uvicorn app.main:app --reload")
    print()
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")

