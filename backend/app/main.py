import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from pathlib import Path
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from app.core.database import init_db
from app.core.redis_client import redis_client
from app.core.config import get_settings
from app.api import auth, users, wallets, trading
from app.services.background_tasks import start_background_tasks, stop_background_tasks

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events."""
    # Startup
    logger.info("Starting up application...")
    
    # Initialize database
    await init_db()
    logger.info("Database initialized")
    
    # Connect to Redis
    await redis_client.connect()
    logger.info("Redis connected")
    
    # Start background tasks
    scheduler = await start_background_tasks()
    logger.info("Background tasks started")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application...")
    
    # Stop background tasks
    await stop_background_tasks(scheduler)
    logger.info("Background tasks stopped")
    
    # Disconnect Redis
    await redis_client.disconnect()
    logger.info("Redis disconnected")


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="Trading Dashboard for Hyperliquid",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files (for avatars)
upload_dir = Path(settings.UPLOAD_DIR)
upload_dir.mkdir(parents=True, exist_ok=True)
app.mount(f"/{settings.UPLOAD_DIR}", StaticFiles(directory=str(upload_dir)), name="uploads")

# Include routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(wallets.router)
app.include_router(trading.router)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Trading Dashboard API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        # Check Redis connection
        redis_healthy = await redis_client.exists("health_check")
        
        return JSONResponse(
            status_code=200,
            content={
                "status": "healthy",
                "redis": "connected" if redis_healthy is not None else "disconnected"
            }
        )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return JSONResponse(
            status_code=503,
            content={"status": "unhealthy", "error": str(e)}
        )


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )

