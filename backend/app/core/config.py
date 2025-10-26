from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://tradingbot:tradingbot123@localhost:5432/trading_dashboard"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    
    # Security
    SECRET_KEY: str = "your-super-secret-key-change-in-production-min-32-chars"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 10080  # 7 days
    
    # Application
    APP_NAME: str = "Trading Dashboard"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    # Upload settings
    MAX_UPLOAD_SIZE: int = 5242880  # 5MB
    UPLOAD_DIR: str = "uploads/avatars"
    ALLOWED_EXTENSIONS: set = {".jpg", ".jpeg", ".png", ".gif"}
    
    # Hyperliquid API
    HYPERLIQUID_API_URL: str = "https://api.hyperliquid.xyz/info"
    HYPERLIQUID_RATE_LIMIT: int = 20  # requests per minute per wallet
    CACHE_TTL: int = 15  # seconds
    
    # Background tasks
    DATA_REFRESH_INTERVAL: int = 15  # seconds
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()

