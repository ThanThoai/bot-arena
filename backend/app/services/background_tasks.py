import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from app.core.config import get_settings
from app.core.redis_client import redis_client
from app.core.database import AsyncSessionLocal
from app.services.hyperliquid import HyperliquidService
from app.services.wallet_service import WalletService
from sqlalchemy import select
from app.models.user import User

logger = logging.getLogger(__name__)
settings = get_settings()


async def refresh_trading_data():
    """
    Background task to refresh trading data for all wallets.
    This runs every 15 seconds to keep data fresh.
    """
    logger.info("Starting trading data refresh...")
    
    try:
        async with AsyncSessionLocal() as db:
            # Get all users
            result = await db.execute(select(User))
            users = result.scalars().all()
            
            hyperliquid = HyperliquidService(redis_client)
            
            for user in users:
                try:
                    # Get user's wallets
                    wallets = await WalletService.get_user_wallets(db, user.id)
                    
                    # Refresh data for each wallet
                    for wallet in wallets:
                        try:
                            # This will fetch fresh data and update the cache
                            await hyperliquid.calculate_wallet_pnl(wallet.address)
                            await hyperliquid.get_wallet_details(wallet.address)
                            logger.debug(f"Refreshed data for wallet {wallet.address}")
                        except Exception as e:
                            logger.error(f"Error refreshing wallet {wallet.address}: {e}")
                    
                    # Clear dashboard cache to force refresh on next request
                    await redis_client.delete(f"dashboard:{user.id}")
                    
                except Exception as e:
                    logger.error(f"Error processing user {user.id}: {e}")
            
            logger.info("Trading data refresh completed")
    
    except Exception as e:
        logger.error(f"Error in trading data refresh task: {e}")


async def cleanup_old_cache():
    """
    Background task to clean up old cache entries.
    Runs every hour.
    """
    logger.info("Starting cache cleanup...")
    
    try:
        # Clear pattern-based caches that might be stale
        await redis_client.clear_pattern("user_state:*")
        await redis_client.clear_pattern("user_fills:*")
        
        logger.info("Cache cleanup completed")
    
    except Exception as e:
        logger.error(f"Error in cache cleanup task: {e}")


async def start_background_tasks() -> AsyncIOScheduler:
    """
    Start all background tasks.
    
    Returns:
        AsyncIOScheduler instance
    """
    scheduler = AsyncIOScheduler()
    
    # Add jobs
    scheduler.add_job(
        refresh_trading_data,
        'interval',
        seconds=settings.DATA_REFRESH_INTERVAL,
        id='refresh_trading_data',
        replace_existing=True
    )
    
    scheduler.add_job(
        cleanup_old_cache,
        'interval',
        hours=1,
        id='cleanup_old_cache',
        replace_existing=True
    )
    
    # Start scheduler
    scheduler.start()
    logger.info("Background task scheduler started")
    
    return scheduler


async def stop_background_tasks(scheduler: AsyncIOScheduler):
    """
    Stop all background tasks.
    
    Args:
        scheduler: AsyncIOScheduler instance
    """
    if scheduler:
        scheduler.shutdown()
        logger.info("Background task scheduler stopped")

