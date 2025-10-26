from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from uuid import UUID


class Position(BaseModel):
    """Open position data."""
    coin: str
    szi: str  # Position size
    entry_px: Optional[str] = None  # Entry price
    position_value: Optional[str] = None
    unrealized_pnl: Optional[str] = None
    liquidation_px: Optional[str] = None
    margin_used: Optional[str] = None
    leverage: Optional[str] = None
    side: str  # "long" or "short"


class Fill(BaseModel):
    """Closed position / fill data."""
    coin: str
    px: str  # Price
    sz: str  # Size
    side: str  # "buy" or "sell"
    time: int  # Unix timestamp in milliseconds
    start_position: str
    dir: str  # Direction
    closed_pnl: str
    hash: str
    oid: int  # Order ID
    fee: str
    tid: int  # Trade ID
    crossed: bool


class AccountState(BaseModel):
    """Account state with balance and margin info."""
    account_value: str
    total_margin_used: str
    total_ntl_pos: str  # Total notional position
    total_raw_usd: str
    withdrawable: str


class WalletSummary(BaseModel):
    """Summary data for a single wallet on the dashboard."""
    wallet_id: UUID
    address: str
    nickname: Optional[str]
    account_value: Optional[str] = "0"
    unrealized_pnl: Optional[str] = "0"
    realized_pnl_24h: Optional[str] = "0"
    total_positions: int = 0
    error: Optional[str] = None


class DashboardResponse(BaseModel):
    """Dashboard data with all wallet summaries."""
    wallets: List[WalletSummary]
    total_account_value: str
    total_unrealized_pnl: str
    total_realized_pnl_24h: str
    last_updated: datetime


class WalletDetailResponse(BaseModel):
    """Detailed wallet data including positions and history."""
    wallet: WalletSummary
    open_positions: List[Position]
    recent_fills: List[Fill]
    account_state: Optional[AccountState]
    last_updated: datetime


class PnLDataPoint(BaseModel):
    """Single P&L data point for charts."""
    timestamp: datetime
    value: float
    realized_pnl: float
    unrealized_pnl: float


class PnLHistoryResponse(BaseModel):
    """Historical P&L data for visualization."""
    wallet_id: UUID
    data_points: List[PnLDataPoint]
    period: str  # "day", "week", "month"

