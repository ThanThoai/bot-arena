from datetime import datetime
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import get_current_user
from app.core.redis_client import get_redis, RedisClient
from app.schemas.trading import DashboardResponse, WalletDetailResponse, WalletSummary
from app.services.wallet_service import WalletService
from app.services.hyperliquid import HyperliquidService
from app.models.user import User

router = APIRouter(prefix="/api/trading", tags=["Trading"])


@router.get("/dashboard", response_model=DashboardResponse)
async def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    redis: RedisClient = Depends(get_redis)
):
    """
    Get dashboard data with P&L summary for all wallets.
    """
    # Check cache first
    cache_key = f"dashboard:{current_user.id}"
    cached_data = await redis.get(cache_key)
    
    if cached_data:
        # Add last_updated timestamp
        cached_data["last_updated"] = datetime.fromisoformat(cached_data["last_updated"])
        return DashboardResponse(**cached_data)
    
    # Get user's wallets
    wallets = await WalletService.get_user_wallets(db, current_user.id)
    
    # Initialize Hyperliquid service
    hyperliquid = HyperliquidService(redis)
    
    # Fetch data for each wallet
    wallet_summaries = []
    total_account_value = 0.0
    total_unrealized_pnl = 0.0
    total_realized_pnl_24h = 0.0
    
    for wallet in wallets:
        pnl_data = await hyperliquid.calculate_wallet_pnl(wallet.address)
        
        summary = WalletSummary(
            wallet_id=wallet.id,
            address=wallet.address,
            nickname=wallet.nickname,
            account_value=pnl_data.get("account_value", "0"),
            unrealized_pnl=pnl_data.get("unrealized_pnl", "0"),
            realized_pnl_24h=pnl_data.get("realized_pnl_24h", "0"),
            total_positions=len(pnl_data.get("open_positions", [])),
            error=pnl_data.get("error")
        )
        
        wallet_summaries.append(summary)
        
        # Accumulate totals (skip if error)
        if not summary.error:
            try:
                total_account_value += float(summary.account_value or 0)
                total_unrealized_pnl += float(summary.unrealized_pnl or 0)
                total_realized_pnl_24h += float(summary.realized_pnl_24h or 0)
            except ValueError:
                pass
    
    response_data = {
        "wallets": [summary.model_dump() for summary in wallet_summaries],
        "total_account_value": str(total_account_value),
        "total_unrealized_pnl": str(total_unrealized_pnl),
        "total_realized_pnl_24h": str(total_realized_pnl_24h),
        "last_updated": datetime.utcnow().isoformat()
    }
    
    # Cache the response
    await redis.set(cache_key, response_data)
    
    response_data["last_updated"] = datetime.fromisoformat(response_data["last_updated"])
    return DashboardResponse(**response_data)


@router.get("/wallet/{wallet_id}", response_model=WalletDetailResponse)
async def get_wallet_details(
    wallet_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    redis: RedisClient = Depends(get_redis)
):
    """
    Get detailed wallet information including positions and fills.
    """
    # Check cache first
    cache_key = f"wallet_details:{wallet_id}"
    cached_data = await redis.get(cache_key)
    
    if cached_data:
        cached_data["last_updated"] = datetime.fromisoformat(cached_data["last_updated"])
        cached_data["wallet"] = WalletSummary(**cached_data["wallet"])
        return WalletDetailResponse(**cached_data)
    
    # Get wallet
    wallet = await WalletService.get_wallet_by_id(db, wallet_id, current_user.id)
    
    # Initialize Hyperliquid service
    hyperliquid = HyperliquidService(redis)
    
    # Get wallet summary
    pnl_data = await hyperliquid.calculate_wallet_pnl(wallet.address)
    wallet_summary = WalletSummary(
        wallet_id=wallet.id,
        address=wallet.address,
        nickname=wallet.nickname,
        account_value=pnl_data.get("account_value", "0"),
        unrealized_pnl=pnl_data.get("unrealized_pnl", "0"),
        realized_pnl_24h=pnl_data.get("realized_pnl_24h", "0"),
        total_positions=len(pnl_data.get("open_positions", [])),
        error=pnl_data.get("error")
    )
    
    # Get detailed wallet data
    details = await hyperliquid.get_wallet_details(wallet.address)
    
    response_data = {
        "wallet": wallet_summary.model_dump(),
        "open_positions": details.get("open_positions", []),
        "recent_fills": details.get("recent_fills", []),
        "account_state": details.get("account_state"),
        "last_updated": datetime.utcnow().isoformat()
    }
    
    # Cache the response
    await redis.set(cache_key, response_data)
    
    response_data["last_updated"] = datetime.fromisoformat(response_data["last_updated"])
    response_data["wallet"] = wallet_summary
    return WalletDetailResponse(**response_data)

