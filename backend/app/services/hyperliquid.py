import httpx
import asyncio
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from app.core.config import get_settings
from app.core.redis_client import RedisClient
import logging

logger = logging.getLogger(__name__)
settings = get_settings()


class HyperliquidService:
    """Service for interacting with Hyperliquid API."""
    
    def __init__(self, redis_client: RedisClient):
        self.api_url = settings.HYPERLIQUID_API_URL
        self.redis_client = redis_client
        self.rate_limit_semaphore = asyncio.Semaphore(settings.HYPERLIQUID_RATE_LIMIT)
    
    async def _make_request(self, payload: Dict[str, Any], cache_key: Optional[str] = None) -> Optional[Dict]:
        """
        Make a request to Hyperliquid API with rate limiting and caching.
        
        Args:
            payload: Request payload
            cache_key: Redis cache key (if caching is desired)
            
        Returns:
            API response data or None on error
        """
        # Check cache first
        if cache_key:
            cached_data = await self.redis_client.get(cache_key)
            if cached_data:
                logger.debug(f"Cache hit for {cache_key}")
                return cached_data
        
        # Rate limiting
        async with self.rate_limit_semaphore:
            try:
                async with httpx.AsyncClient(timeout=10.0) as client:
                    response = await client.post(self.api_url, json=payload)
                    response.raise_for_status()
                    data = response.json()
                    
                    # Cache the response
                    if cache_key and data:
                        await self.redis_client.set(cache_key, data, ttl=settings.CACHE_TTL)
                    
                    return data
            
            except httpx.HTTPStatusError as e:
                if e.response.status_code == 429:
                    logger.warning("Rate limit exceeded, waiting...")
                    await asyncio.sleep(1)
                    return await self._make_request(payload, cache_key)
                logger.error(f"HTTP error: {e}")
                return None
            
            except Exception as e:
                logger.error(f"Request error: {e}")
                return None
    
    async def get_user_state(self, address: str) -> Optional[Dict]:
        """
        Get user's account state including positions and balance.
        
        Args:
            address: Wallet address
            
        Returns:
            User state data including:
            - assetPositions: List of open positions
            - marginSummary: Account balance and margin info
            - crossMarginSummary: Cross margin details
        """
        payload = {
            "type": "clearinghouseState",
            "user": address
        }
        cache_key = f"user_state:{address}"
        return await self._make_request(payload, cache_key)
    
    async def get_user_fills(self, address: str, limit: int = 100) -> Optional[List[Dict]]:
        """
        Get user's trading history (fills/closed positions).
        
        Args:
            address: Wallet address
            limit: Maximum number of fills to retrieve
            
        Returns:
            List of fill data
        """
        payload = {
            "type": "userFills",
            "user": address
        }
        cache_key = f"user_fills:{address}"
        data = await self._make_request(payload, cache_key)
        
        if data and isinstance(data, list):
            return data[:limit]
        return []
    
    async def get_meta_and_asset_contexts(self) -> Optional[Dict]:
        """
        Get market metadata and asset contexts.
        This is used for calculating P&L and getting current prices.
        
        Returns:
            Dictionary with 'universe' containing asset information
        """
        payload = {"type": "meta"}
        cache_key = "market_meta"
        return await self._make_request(payload, cache_key)
    
    async def get_all_mids(self) -> Optional[Dict[str, str]]:
        """
        Get current mid prices for all assets.
        
        Returns:
            Dictionary mapping coin symbols to mid prices
        """
        payload = {"type": "allMids"}
        cache_key = "all_mids"
        return await self._make_request(payload, cache_key)
    
    async def calculate_wallet_pnl(self, address: str) -> Dict[str, Any]:
        """
        Calculate comprehensive P&L data for a wallet.
        
        Args:
            address: Wallet address
            
        Returns:
            Dictionary containing:
            - account_value: Total account value
            - unrealized_pnl: Unrealized P&L from open positions
            - realized_pnl_24h: Realized P&L in last 24 hours
            - open_positions: List of open positions
            - margin_used: Total margin used
        """
        result = {
            "account_value": "0",
            "unrealized_pnl": "0",
            "realized_pnl_24h": "0",
            "open_positions": [],
            "margin_used": "0",
            "error": None
        }
        
        try:
            # Get user state
            user_state = await self.get_user_state(address)
            if not user_state:
                result["error"] = "Failed to fetch user state"
                return result
            
            # Extract account info
            margin_summary = user_state.get("marginSummary", {})
            result["account_value"] = margin_summary.get("accountValue", "0")
            result["margin_used"] = margin_summary.get("totalMarginUsed", "0")
            
            # Extract open positions
            asset_positions = user_state.get("assetPositions", [])
            total_unrealized = 0.0
            
            for position in asset_positions:
                pos_data = position.get("position", {})
                if pos_data.get("szi", "0") != "0":  # Has open position
                    unrealized_pnl = float(pos_data.get("unrealizedPnl", "0"))
                    total_unrealized += unrealized_pnl
                    
                    result["open_positions"].append({
                        "coin": pos_data.get("coin", ""),
                        "szi": pos_data.get("szi", "0"),
                        "entry_px": pos_data.get("entryPx"),
                        "position_value": pos_data.get("positionValue"),
                        "unrealized_pnl": str(unrealized_pnl),
                        "liquidation_px": pos_data.get("liquidationPx"),
                        "margin_used": pos_data.get("marginUsed"),
                        "leverage": pos_data.get("leverage", {}).get("value"),
                        "side": "long" if float(pos_data.get("szi", "0")) > 0 else "short"
                    })
            
            result["unrealized_pnl"] = str(total_unrealized)
            
            # Get fills for realized P&L calculation
            fills = await self.get_user_fills(address, limit=1000)
            if fills:
                # Calculate realized P&L in last 24 hours
                now = datetime.utcnow()
                cutoff_time = int((now - timedelta(hours=24)).timestamp() * 1000)
                
                realized_24h = 0.0
                for fill in fills:
                    if fill.get("time", 0) >= cutoff_time:
                        closed_pnl = float(fill.get("closedPnl", "0"))
                        realized_24h += closed_pnl
                
                result["realized_pnl_24h"] = str(realized_24h)
        
        except Exception as e:
            logger.error(f"Error calculating P&L for {address}: {e}")
            result["error"] = str(e)
        
        return result
    
    async def get_wallet_details(self, address: str) -> Dict[str, Any]:
        """
        Get detailed wallet information including positions and recent fills.
        
        Args:
            address: Wallet address
            
        Returns:
            Dictionary with detailed wallet data
        """
        result = {
            "open_positions": [],
            "recent_fills": [],
            "account_state": None,
            "error": None
        }
        
        try:
            # Get user state
            user_state = await self.get_user_state(address)
            if user_state:
                # Extract account state
                margin_summary = user_state.get("marginSummary", {})
                result["account_state"] = {
                    "account_value": margin_summary.get("accountValue", "0"),
                    "total_margin_used": margin_summary.get("totalMarginUsed", "0"),
                    "total_ntl_pos": margin_summary.get("totalNtlPos", "0"),
                    "total_raw_usd": margin_summary.get("totalRawUsd", "0"),
                    "withdrawable": user_state.get("withdrawable", "0")
                }
                
                # Extract open positions
                asset_positions = user_state.get("assetPositions", [])
                for position in asset_positions:
                    pos_data = position.get("position", {})
                    if pos_data.get("szi", "0") != "0":
                        result["open_positions"].append({
                            "coin": pos_data.get("coin", ""),
                            "szi": pos_data.get("szi", "0"),
                            "entry_px": pos_data.get("entryPx"),
                            "position_value": pos_data.get("positionValue"),
                            "unrealized_pnl": pos_data.get("unrealizedPnl"),
                            "liquidation_px": pos_data.get("liquidationPx"),
                            "margin_used": pos_data.get("marginUsed"),
                            "leverage": pos_data.get("leverage", {}).get("value"),
                            "side": "long" if float(pos_data.get("szi", "0")) > 0 else "short"
                        })
            
            # Get recent fills
            fills = await self.get_user_fills(address, limit=50)
            if fills:
                result["recent_fills"] = fills
        
        except Exception as e:
            logger.error(f"Error getting wallet details for {address}: {e}")
            result["error"] = str(e)
        
        return result

