import uuid
from datetime import datetime
from sqlalchemy import Column, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.core.database import Base


class PositionCache(Base):
    """Cache table for storing position data to improve performance."""
    
    __tablename__ = "position_caches"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    wallet_id = Column(UUID(as_uuid=True), ForeignKey("wallets.id", ondelete="CASCADE"), nullable=False, index=True)
    position_data = Column(JSONB, nullable=False)  # Store positions, fills, and account state
    cached_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Relationships
    wallet = relationship("Wallet", back_populates="position_caches")
    
    def __repr__(self):
        return f"<PositionCache(id={self.id}, wallet_id={self.wallet_id}, cached_at={self.cached_at})>"

