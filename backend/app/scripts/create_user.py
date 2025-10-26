"""
Script to create an initial user for the trading dashboard.
Run with: python -m app.scripts.create_user
"""
import asyncio
from getpass import getpass
from app.core.database import AsyncSessionLocal
from app.models.user import User
from app.core.security import get_password_hash
from sqlalchemy import select


async def create_user():
    """Create a new user interactively."""
    print("=== Create Trading Dashboard User ===\n")
    
    username = input("Enter username: ").strip()
    if not username:
        print("Error: Username cannot be empty")
        return
    
    email = input("Enter email (optional, press Enter to skip): ").strip() or None
    
    password = getpass("Enter password: ")
    password_confirm = getpass("Confirm password: ")
    
    if password != password_confirm:
        print("Error: Passwords do not match")
        return
    
    if len(password) < 8:
        print("Error: Password must be at least 8 characters")
        return
    
    async with AsyncSessionLocal() as db:
        # Check if username exists
        result = await db.execute(select(User).where(User.username == username))
        if result.scalar_one_or_none():
            print(f"Error: Username '{username}' already exists")
            return
        
        # Check if email exists (if provided)
        if email:
            result = await db.execute(select(User).where(User.email == email))
            if result.scalar_one_or_none():
                print(f"Error: Email '{email}' already exists")
                return
        
        # Create user
        hashed_password = get_password_hash(password)
        user = User(
            username=username,
            email=email,
            hashed_password=hashed_password
        )
        
        db.add(user)
        await db.commit()
        await db.refresh(user)
        
        print(f"\n✓ User created successfully!")
        print(f"  ID: {user.id}")
        print(f"  Username: {user.username}")
        print(f"  Email: {user.email or 'Not provided'}")
        print(f"\nYou can now login with these credentials.")


if __name__ == "__main__":
    asyncio.run(create_user())

