# Quick Reference Guide

Fast reference for common tasks and commands.

---

## 🚀 Quick Start

### First Time Setup (Docker)
```bash
# 1. Copy environment file
cp .env.example .env

# 2. Start all services
docker-compose up -d

# 3. Run migrations
docker-compose exec backend alembic upgrade head

# 4. Create user
docker-compose exec backend python -m app.scripts.create_user

# 5. Open browser
# http://localhost:3000
```

### Using Quick Start Script
```bash
./scripts/quick-start.sh
```

---

## 📦 Docker Commands

### Start Services
```bash
docker-compose up -d              # Start in background
docker-compose up                 # Start with logs
```

### Stop Services
```bash
docker-compose down               # Stop all
docker-compose down -v            # Stop and remove volumes
```

### View Logs
```bash
docker-compose logs               # All logs
docker-compose logs -f            # Follow logs
docker-compose logs backend       # Backend only
docker-compose logs frontend      # Frontend only
```

### Restart Services
```bash
docker-compose restart            # All services
docker-compose restart backend    # Backend only
docker-compose restart frontend   # Frontend only
```

### Execute Commands
```bash
# Backend shell
docker-compose exec backend bash

# Frontend shell
docker-compose exec frontend sh

# Database shell
docker-compose exec postgres psql -U tradingbot trading_dashboard

# Redis CLI
docker-compose exec redis redis-cli
```

---

## 🗄️ Database Commands

### Migrations
```bash
# Create migration
docker-compose exec backend alembic revision --autogenerate -m "description"

# Apply migrations
docker-compose exec backend alembic upgrade head

# Rollback
docker-compose exec backend alembic downgrade -1

# Check current version
docker-compose exec backend alembic current
```

### Database Access
```bash
# Connect to database
docker-compose exec postgres psql -U tradingbot trading_dashboard

# Backup database
docker-compose exec postgres pg_dump -U tradingbot trading_dashboard > backup.sql

# Restore database
docker-compose exec -T postgres psql -U tradingbot trading_dashboard < backup.sql

# Reset database (WARNING: deletes all data!)
docker-compose down -v
docker-compose up -d postgres
docker-compose exec backend alembic upgrade head
```

---

## 👤 User Management

### Create User
```bash
# Interactive
docker-compose exec backend python -m app.scripts.create_user

# Non-interactive (manual)
docker-compose exec backend python -c "
from app.core.database import AsyncSessionLocal
from app.models.user import User
from app.core.security import get_password_hash
import asyncio

async def create():
    async with AsyncSessionLocal() as db:
        user = User(
            username='admin',
            email='admin@example.com',
            hashed_password=get_password_hash('password123')
        )
        db.add(user)
        await db.commit()
asyncio.run(create())
"
```

---

## 🔍 Debugging

### Check Service Status
```bash
docker-compose ps                          # Container status
docker-compose logs backend --tail=50      # Recent backend logs
docker-compose logs frontend --tail=50     # Recent frontend logs
```

### Health Checks
```bash
# Backend health
curl http://localhost:8000/health

# API docs
open http://localhost:8000/docs

# Frontend
open http://localhost:3000
```

### Clear Caches
```bash
# Redis cache
docker-compose exec redis redis-cli FLUSHDB

# Frontend build cache
docker-compose exec frontend rm -rf .next
docker-compose restart frontend
```

---

## 🌐 Access URLs

```
Frontend:        http://localhost:3000
Backend API:     http://localhost:8000
API Docs:        http://localhost:8000/docs
Health Check:    http://localhost:8000/health
```

---

## 🔧 Development Workflow

### Code Changes

**Backend changes:**
- Auto-reloads in development
- No restart needed
- Check logs for errors

**Frontend changes:**
- Fast refresh in browser
- No restart needed
- Check browser console

**Environment variable changes:**
```bash
docker-compose down
# Update .env
docker-compose up -d
```

**Database model changes:**
```bash
# Create migration
docker-compose exec backend alembic revision --autogenerate -m "add field"

# Apply migration
docker-compose exec backend alembic upgrade head
```

---

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Find process
lsof -i :8000
lsof -i :3000

# Kill process
kill -9 <PID>

# Or use different ports in docker-compose.yml
```

### Container Won't Start
```bash
# Check logs
docker-compose logs <service>

# Remove and recreate
docker-compose down
docker-compose up -d --force-recreate
```

### Database Connection Failed
```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# Check logs
docker-compose logs postgres

# Restart database
docker-compose restart postgres
```

### Redis Connection Failed
```bash
# Check if Redis is running
docker-compose exec redis redis-cli ping

# Should return: PONG

# Restart Redis
docker-compose restart redis
```

### Frontend Can't Connect to Backend
```bash
# Check NEXT_PUBLIC_API_URL
cat frontend/.env.local

# Should be: NEXT_PUBLIC_API_URL=http://localhost:8000

# Check backend is running
curl http://localhost:8000/health
```

---

## 📝 Common Tasks

### Add New Wallet
1. Login to dashboard
2. Go to Profile
3. Enter wallet address (0x...)
4. Add optional nickname
5. Click "Add Wallet"

### View Wallet Details
1. Go to Dashboard
2. Click on wallet card
3. View positions and history

### Update Profile
1. Go to Profile
2. Update username/email
3. Click "Update Profile"

### Upload Avatar
1. Go to Profile
2. Choose image file
3. Click "Upload Avatar"

### Check Application Logs
```bash
# All logs
docker-compose logs -f

# Backend only
docker-compose logs -f backend

# Frontend only
docker-compose logs -f frontend

# Last 100 lines
docker-compose logs --tail=100 backend
```

---

## 🔐 Security Checklist

### Before Production

- [ ] Change SECRET_KEY in .env
- [ ] Use strong database password
- [ ] Configure CORS properly
- [ ] Enable HTTPS
- [ ] Update NEXT_PUBLIC_API_URL
- [ ] Configure firewall
- [ ] Set up backups
- [ ] Enable monitoring
- [ ] Review file permissions
- [ ] Set up SSL certificates

---

## 📊 Monitoring

### Check System Resources
```bash
# Container resources
docker stats

# Disk usage
docker system df

# Network
docker network ls
```

### Application Metrics
```bash
# Number of users
docker-compose exec postgres psql -U tradingbot trading_dashboard -c "SELECT COUNT(*) FROM users;"

# Number of wallets
docker-compose exec postgres psql -U tradingbot trading_dashboard -c "SELECT COUNT(*) FROM wallets;"

# Redis keys
docker-compose exec redis redis-cli DBSIZE

# Redis memory
docker-compose exec redis redis-cli INFO memory
```

---

## 🔄 Updates

### Update Application
```bash
# Pull latest code
git pull

# Rebuild containers
docker-compose down
docker-compose build
docker-compose up -d

# Run new migrations
docker-compose exec backend alembic upgrade head
```

### Update Dependencies

**Backend:**
```bash
docker-compose exec backend pip install -r requirements.txt
docker-compose restart backend
```

**Frontend:**
```bash
docker-compose exec frontend npm install
docker-compose restart frontend
```

---

## 🧹 Cleanup

### Remove Everything
```bash
# Stop and remove containers, volumes, networks
docker-compose down -v

# Remove images
docker-compose down --rmi all

# Clean Docker system
docker system prune -a
```

### Keep Data, Remove Containers
```bash
docker-compose down
```

### Reset Database Only
```bash
docker-compose down postgres
docker volume rm trading-bot_postgres_data
docker-compose up -d postgres
docker-compose exec backend alembic upgrade head
```

---

## 📚 Documentation Files

- `README.md` - Project overview
- `SETUP.md` - Detailed setup guide
- `API_DOCUMENTATION.md` - API reference
- `DEPLOYMENT.md` - Production deployment
- `PROJECT_STRUCTURE.md` - Code organization
- `FEATURES.md` - Feature list
- `QUICK_REFERENCE.md` - This file

---

## 🆘 Getting Help

1. Check logs: `docker-compose logs`
2. Check health: `curl http://localhost:8000/health`
3. Review documentation files
4. Check GitHub issues
5. Verify environment variables

---

## 💡 Tips

- Use `docker-compose logs -f` to watch logs in real-time
- Add `--tail=100` to see only recent log entries
- Use `docker-compose ps` to quickly check service status
- Bookmark `http://localhost:8000/docs` for API testing
- Enable browser DevTools Network tab to debug API calls
- Check Redis cache with `redis-cli KEYS "*"` to see what's cached

---

## ⚡ Performance Tips

- Restart services if memory usage is high
- Clear Redis cache periodically
- Vacuum PostgreSQL database monthly
- Monitor disk space regularly
- Check background task logs for errors
- Use `docker stats` to monitor resource usage

---

## 🎯 Key Endpoints Quick Access

```bash
# Health check
curl http://localhost:8000/health

# Login
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"password123"}'

# Get dashboard (replace TOKEN)
curl http://localhost:8000/api/trading/dashboard \
  -H "Authorization: Bearer TOKEN"

# Get current user (replace TOKEN)
curl http://localhost:8000/api/auth/me \
  -H "Authorization: Bearer TOKEN"
```

---

**Quick Help**: For detailed help on any topic, see the main documentation files listed above.

**Emergency**: If something breaks, run `docker-compose restart` to restart all services.

**Reset Everything**: `docker-compose down -v && docker-compose up -d` (WARNING: deletes data)

---

Last Updated: October 26, 2025

