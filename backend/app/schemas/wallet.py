from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict, validator
from uuid import UUID
import re


class WalletBase(BaseModel):
    address: str = Field(..., min_length=42, max_length=42)
    nickname: Optional[str] = Field(None, max_length=100)
    
    @validator('address')
    def validate_ethereum_address(cls, v):
        """Validate Ethereum address format."""
        if not re.match(r'^0x[a-fA-F0-9]{40}$', v):
            raise ValueError('Invalid Ethereum address format')
        return v.lower()  # Normalize to lowercase


class WalletCreate(WalletBase):
    pass


class WalletUpdate(BaseModel):
    nickname: Optional[str] = Field(None, max_length=100)


class WalletResponse(WalletBase):
    id: UUID
    user_id: UUID
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

