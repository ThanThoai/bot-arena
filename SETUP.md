# Trading Dashboard - Complete Setup Guide

This guide will walk you through setting up the Trading Dashboard application step by step.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Quick Start (Docker)](#quick-start-docker)
3. [Manual Installation](#manual-installation)
4. [Configuration](#configuration)
5. [Database Setup](#database-setup)
6. [Creating First User](#creating-first-user)
7. [Starting the Application](#starting-the-application)
8. [Hyperliquid API Integration](#hyperliquid-api-integration)
9. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Option 1: Docker (Recommended)
- Docker Desktop or Docker Engine (20.10+)
- Docker Compose (2.0+)

### Option 2: Manual Installation
- Python 3.11 or higher
- Node.js 18 or higher
- PostgreSQL 15 or higher
- Redis 7 or higher
- pip (Python package manager)
- npm (Node.js package manager)

---

## Quick Start (Docker)

This is the easiest way to get started. All services will run in containers.

### Step 1: Clone and Navigate to Project

```bash
cd /home/buithoai/Desktop/work/trading-bot
```

### Step 2: Create Environment File

```bash
cp .env.example .env
```

### Step 3: Edit Environment Variables

Open `.env` and update the following critical settings:

```env
# IMPORTANT: Change this to a secure random string (min 32 characters)
SECRET_KEY=your-super-secure-random-string-min-32-chars-change-this

# Database credentials (you can keep defaults for development)
POSTGRES_USER=tradingbot
POSTGRES_PASSWORD=tradingbot123
POSTGRES_DB=trading_dashboard

# Frontend URL (update if deploying to production)
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Step 4: Start All Services

```bash
docker-compose up -d
```

This will start:
- PostgreSQL (port 5432)
- Redis (port 6379)
- Backend API (port 8000)
- Frontend (port 3000)

### Step 5: Run Database Migrations

```bash
docker-compose exec backend alembic upgrade head
```

### Step 6: Create Initial User

```bash
docker-compose exec backend python -m app.scripts.create_user
```

Follow the prompts to create your user account.

### Step 7: Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

### Step 8: Login and Add Wallets

1. Go to http://localhost:3000
2. Login with the credentials you created
3. Navigate to Profile
4. Add your Hyperliquid wallet addresses

That's it! The application will automatically start fetching and updating data every 15 seconds.

---

## Manual Installation

If you prefer not to use Docker, follow these steps:

### Backend Setup

#### 1. Install PostgreSQL

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

**macOS:**
```bash
brew install postgresql@15
brew services start postgresql@15
```

#### 2. Install Redis

**Ubuntu/Debian:**
```bash
sudo apt install redis-server
sudo systemctl start redis-server
sudo systemctl enable redis-server
```

**macOS:**
```bash
brew install redis
brew services start redis
```

#### 3. Create Database

```bash
sudo -u postgres psql
```

In PostgreSQL shell:
```sql
CREATE DATABASE trading_dashboard;
CREATE USER tradingbot WITH PASSWORD 'tradingbot123';
GRANT ALL PRIVILEGES ON DATABASE trading_dashboard TO tradingbot;
\q
```

#### 4. Setup Python Backend

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env with your settings
nano .env  # or use your preferred editor

# Run migrations
alembic upgrade head

# Create initial user
python -m app.scripts.create_user

# Start the backend server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The backend will be available at http://localhost:8000

### Frontend Setup

Open a new terminal:

```bash
cd frontend

# Install dependencies
npm install

# Create .env.local file
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

# Start development server
npm run dev
```

The frontend will be available at http://localhost:3000

---

## Configuration

### Backend Configuration (.env)

```env
# Database
DATABASE_URL=postgresql://tradingbot:tradingbot123@localhost:5432/trading_dashboard

# Redis
REDIS_URL=redis://localhost:6379

# Security - IMPORTANT: Change in production!
SECRET_KEY=your-super-secret-key-min-32-chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080  # 7 days

# Environment
ENVIRONMENT=development  # Use 'production' for production

# Upload Settings
MAX_UPLOAD_SIZE=5242880  # 5MB
UPLOAD_DIR=uploads/avatars

# Hyperliquid API
HYPERLIQUID_API_URL=https://api.hyperliquid.xyz/info
HYPERLIQUID_RATE_LIMIT=20
CACHE_TTL=15

# Background Tasks
DATA_REFRESH_INTERVAL=15  # seconds
```

### Frontend Configuration (.env.local)

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

For production, update this to your actual backend URL:
```env
NEXT_PUBLIC_API_URL=https://api.yourdomain.com
```

---

## Database Setup

### Running Migrations

To apply database migrations:

```bash
# With Docker
docker-compose exec backend alembic upgrade head

# Without Docker
cd backend
source venv/bin/activate
alembic upgrade head
```

### Creating New Migrations

If you modify database models:

```bash
# Generate migration
alembic revision --autogenerate -m "Description of changes"

# Apply migration
alembic upgrade head
```

### Resetting Database

**WARNING**: This deletes all data!

```bash
# With Docker
docker-compose down -v
docker-compose up -d postgres redis
docker-compose exec backend alembic upgrade head

# Without Docker
dropdb trading_dashboard
createdb trading_dashboard
alembic upgrade head
```

---

## Creating First User

### Interactive Method

```bash
# With Docker
docker-compose exec backend python -m app.scripts.create_user

# Without Docker
cd backend
source venv/bin/activate
python -m app.scripts.create_user
```

Follow the prompts:
- Enter username
- Enter email (optional)
- Enter password
- Confirm password

### Direct Database Method

If you need to create a user directly:

```python
# Create a Python script create_admin.py
import asyncio
from app.core.database import AsyncSessionLocal
from app.models.user import User
from app.core.security import get_password_hash

async def create_admin():
    async with AsyncSessionLocal() as db:
        user = User(
            username="admin",
            email="admin@example.com",
            hashed_password=get_password_hash("your-secure-password")
        )
        db.add(user)
        await db.commit()
        print("Admin user created!")

asyncio.run(create_admin())
```

---

## Starting the Application

### Development Mode

**With Docker:**
```bash
docker-compose up
```

**Without Docker:**

Terminal 1 (Backend):
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Terminal 2 (Frontend):
```bash
cd frontend
npm run dev
```

### Production Mode

**Build Frontend:**
```bash
cd frontend
npm run build
npm start
```

**Run Backend with Gunicorn:**
```bash
cd backend
source venv/bin/activate
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

---

## Hyperliquid API Integration

### Understanding the API

The application uses Hyperliquid's public API to fetch trading data. No API key is required for read-only operations.

### API Endpoints Used

1. **User State** - `/info` with type `clearinghouseState`
   - Retrieves account balance and open positions
   - Called every 15 seconds per wallet

2. **User Fills** - `/info` with type `userFills`
   - Retrieves trading history
   - Called every 15 seconds per wallet

3. **Market Data** - `/info` with type `meta` and `allMids`
   - Retrieves market information and prices
   - Cached globally

### Rate Limiting

- Hyperliquid allows ~1200 requests/minute
- The app implements:
  - Redis caching (15-second TTL)
  - Request throttling (20 req/min per wallet)
  - Exponential backoff on errors

### Data Refresh Strategy

```
┌─────────────────┐
│  Background     │
│  Task (15s)     │
└────────┬────────┘
         │
         ├──> Fetch wallet data
         │
         ├──> Update Redis cache
         │
         └──> Clear stale dashboard cache
```

### Adding Your Wallet

1. Login to the dashboard
2. Go to Profile
3. Click "Add Wallet"
4. Enter your Hyperliquid wallet address (0x...)
5. Optionally add a nickname
6. Click "Add Wallet"

The system will immediately start fetching data for your wallet.

### Wallet Address Format

- Must be a valid Ethereum address
- Format: `0x` followed by 40 hexadecimal characters
- Example: `0x1234567890123456789012345678901234567890`

---

## Troubleshooting

### Backend Issues

**Issue: "Database connection failed"**

```bash
# Check if PostgreSQL is running
docker-compose ps postgres
# or
sudo systemctl status postgresql

# Test connection
psql -h localhost -U tradingbot -d trading_dashboard
```

**Issue: "Redis connection failed"**

```bash
# Check if Redis is running
docker-compose ps redis
# or
sudo systemctl status redis-server

# Test connection
redis-cli ping
# Should return: PONG
```

**Issue: "Module not found"**

```bash
# Reinstall dependencies
cd backend
pip install -r requirements.txt
```

**Issue: "Migration failed"**

```bash
# Check migration status
alembic current

# Downgrade and re-upgrade
alembic downgrade -1
alembic upgrade head
```

### Frontend Issues

**Issue: "Cannot connect to API"**

1. Check if backend is running:
   ```bash
   curl http://localhost:8000/health
   ```

2. Check `.env.local`:
   ```bash
   cat .env.local
   # Should show: NEXT_PUBLIC_API_URL=http://localhost:8000
   ```

3. Check CORS settings in backend

**Issue: "Module not found"**

```bash
cd frontend
rm -rf node_modules .next
npm install
npm run dev
```

**Issue: "Build failed"**

```bash
# Clear cache and rebuild
cd frontend
rm -rf .next
npm run build
```

### Docker Issues

**Issue: "Port already in use"**

```bash
# Find process using port
lsof -i :8000
lsof -i :3000

# Kill process or change port in docker-compose.yml
```

**Issue: "Container keeps restarting"**

```bash
# Check logs
docker-compose logs backend
docker-compose logs frontend

# Restart specific service
docker-compose restart backend
```

**Issue: "Out of disk space"**

```bash
# Clean up Docker
docker system prune -a
docker volume prune
```

### Hyperliquid API Issues

**Issue: "Rate limit exceeded"**

- The app automatically handles rate limits
- Wait 60 seconds and retry
- Check if you have multiple instances running

**Issue: "Invalid wallet address"**

- Ensure address starts with `0x`
- Must be exactly 42 characters
- Must contain only hexadecimal characters (0-9, a-f)

**Issue: "No data showing"**

- Check if wallet has any trading history
- Wait up to 15 seconds for first data fetch
- Check backend logs for errors

### Common Errors

**"401 Unauthorized"**
- Token expired - logout and login again
- Check SECRET_KEY in .env

**"500 Internal Server Error"**
- Check backend logs
- Ensure database is accessible
- Check Redis connection

**"Network Error"**
- Check if backend is running
- Check CORS settings
- Verify API URL in frontend config

---

## Health Checks

### Backend Health

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "redis": "connected"
}
```

### Database Health

```bash
docker-compose exec postgres pg_isready
# or
pg_isready -h localhost -U tradingbot
```

### Redis Health

```bash
docker-compose exec redis redis-cli ping
# or
redis-cli ping
```

---

## Logs

### Viewing Logs

**Docker:**
```bash
# All services
docker-compose logs

# Specific service
docker-compose logs backend
docker-compose logs frontend

# Follow logs
docker-compose logs -f backend
```

**Manual:**
- Backend logs appear in terminal
- Frontend logs appear in browser console and terminal

### Log Locations

- Backend: stdout (or specified log file)
- Frontend: Browser console for client-side, terminal for server-side
- PostgreSQL: `/var/log/postgresql/` or Docker logs
- Redis: `/var/log/redis/` or Docker logs

---

## Next Steps

After successful setup:

1. ✅ Login to the dashboard
2. ✅ Update your profile
3. ✅ Upload an avatar
4. ✅ Add your Hyperliquid wallet addresses
5. ✅ Monitor your trading performance
6. ✅ View detailed position information

For production deployment, see `DEPLOYMENT.md` (if available) or refer to the main README.md.

## Support

For issues and questions:
1. Check this troubleshooting guide
2. Review application logs
3. Check Hyperliquid API status
4. Open an issue on GitHub

## Security Reminders

- ✅ Change `SECRET_KEY` in production
- ✅ Use strong database passwords
- ✅ Enable HTTPS in production
- ✅ Keep dependencies updated
- ✅ Regularly backup your database
- ✅ Monitor API rate limits
- ✅ Implement proper firewall rules

Good luck with your trading dashboard! 🚀

