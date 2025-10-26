from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas.wallet import WalletCreate, WalletUpdate, WalletResponse
from app.services.wallet_service import WalletService
from app.models.user import User
from app.core.redis_client import get_redis, RedisClient

router = APIRouter(prefix="/api/wallets", tags=["Wallets"])


@router.get("", response_model=List[WalletResponse])
async def get_wallets(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all wallets for the current user.
    """
    wallets = await WalletService.get_user_wallets(db, current_user.id)
    return wallets


@router.post("", response_model=WalletResponse, status_code=status.HTTP_201_CREATED)
async def create_wallet(
    wallet_data: WalletCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    redis: RedisClient = Depends(get_redis)
):
    """
    Add a new wallet address for the current user.
    """
    wallet = await WalletService.create_wallet(db, current_user, wallet_data)
    
    # Clear dashboard cache
    await redis.delete(f"dashboard:{current_user.id}")
    
    return wallet


@router.get("/{wallet_id}", response_model=WalletResponse)
async def get_wallet(
    wallet_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific wallet by ID.
    """
    wallet = await WalletService.get_wallet_by_id(db, wallet_id, current_user.id)
    return wallet


@router.put("/{wallet_id}", response_model=WalletResponse)
async def update_wallet(
    wallet_id: UUID,
    wallet_data: WalletUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    redis: RedisClient = Depends(get_redis)
):
    """
    Update a wallet (nickname).
    """
    wallet = await WalletService.get_wallet_by_id(db, wallet_id, current_user.id)
    updated_wallet = await WalletService.update_wallet(db, wallet, wallet_data)
    
    # Clear dashboard cache
    await redis.delete(f"dashboard:{current_user.id}")
    
    return updated_wallet


@router.delete("/{wallet_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_wallet(
    wallet_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    redis: RedisClient = Depends(get_redis)
):
    """
    Delete a wallet.
    """
    wallet = await WalletService.get_wallet_by_id(db, wallet_id, current_user.id)
    await WalletService.delete_wallet(db, wallet)
    
    # Clear caches
    await redis.delete(f"dashboard:{current_user.id}")
    await redis.delete(f"wallet_details:{wallet_id}")
    await redis.clear_pattern(f"user_state:{wallet.address}")
    await redis.clear_pattern(f"user_fills:{wallet.address}")
    
    return None

