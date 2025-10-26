from typing import List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException, status
from app.models.wallet import Wallet
from app.models.user import User
from app.schemas.wallet import WalletCreate, WalletUpdate


class WalletService:
    """Service for wallet management operations."""
    
    @staticmethod
    async def create_wallet(db: AsyncSession, user: User, wallet_data: WalletCreate) -> Wallet:
        """
        Create a new wallet for a user.
        
        Args:
            db: Database session
            user: User who owns the wallet
            wallet_data: Wallet creation data
            
        Returns:
            Created wallet
            
        Raises:
            HTTPException: If wallet address already exists for this user
        """
        # Check if wallet already exists for this user
        result = await db.execute(
            select(Wallet).where(
                Wallet.user_id == user.id,
                Wallet.address == wallet_data.address
            )
        )
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Wallet address already added"
            )
        
        # Create wallet
        wallet = Wallet(
            user_id=user.id,
            address=wallet_data.address,
            nickname=wallet_data.nickname
        )
        
        db.add(wallet)
        await db.commit()
        await db.refresh(wallet)
        
        return wallet
    
    @staticmethod
    async def get_user_wallets(db: AsyncSession, user_id: UUID) -> List[Wallet]:
        """
        Get all wallets for a user.
        
        Args:
            db: Database session
            user_id: User ID
            
        Returns:
            List of wallets
        """
        result = await db.execute(
            select(Wallet).where(Wallet.user_id == user_id).order_by(Wallet.created_at)
        )
        return list(result.scalars().all())
    
    @staticmethod
    async def get_wallet_by_id(db: AsyncSession, wallet_id: UUID, user_id: UUID) -> Wallet:
        """
        Get a wallet by ID, ensuring it belongs to the user.
        
        Args:
            db: Database session
            wallet_id: Wallet ID
            user_id: User ID
            
        Returns:
            Wallet
            
        Raises:
            HTTPException: If wallet not found or doesn't belong to user
        """
        result = await db.execute(
            select(Wallet).where(
                Wallet.id == wallet_id,
                Wallet.user_id == user_id
            )
        )
        wallet = result.scalar_one_or_none()
        
        if not wallet:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Wallet not found"
            )
        
        return wallet
    
    @staticmethod
    async def update_wallet(
        db: AsyncSession,
        wallet: Wallet,
        wallet_data: WalletUpdate
    ) -> Wallet:
        """
        Update a wallet.
        
        Args:
            db: Database session
            wallet: Wallet to update
            wallet_data: Updated wallet data
            
        Returns:
            Updated wallet
        """
        if wallet_data.nickname is not None:
            wallet.nickname = wallet_data.nickname
        
        await db.commit()
        await db.refresh(wallet)
        
        return wallet
    
    @staticmethod
    async def delete_wallet(db: AsyncSession, wallet: Wallet) -> None:
        """
        Delete a wallet.
        
        Args:
            db: Database session
            wallet: Wallet to delete
        """
        await db.delete(wallet)
        await db.commit()

