# Production Deployment Guide

This guide covers deploying the Trading Dashboard to a production environment.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Server Setup](#server-setup)
3. [SSL/TLS Configuration](#ssltls-configuration)
4. [Database Configuration](#database-configuration)
5. [Environment Variables](#environment-variables)
6. [Backend Deployment](#backend-deployment)
7. [Frontend Deployment](#frontend-deployment)
8. [Reverse Proxy (Nginx)](#reverse-proxy-nginx)
9. [Process Management](#process-management)
10. [Monitoring](#monitoring)
11. [Backups](#backups)
12. [Security Hardening](#security-hardening)

---

## Prerequisites

- Ubuntu 20.04+ or similar Linux distribution
- Root or sudo access
- Domain name with DNS configured
- At least 2GB RAM, 20GB disk space
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+

---

## Server Setup

### Update System

```bash
sudo apt update
sudo apt upgrade -y
```

### Install Dependencies

```bash
# System packages
sudo apt install -y build-essential python3-pip python3-dev \
    libpq-dev nginx certbot python3-certbot-nginx \
    supervisor git curl

# PostgreSQL
sudo apt install -y postgresql postgresql-contrib

# Redis
sudo apt install -y redis-server

# Node.js
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs
```

---

## SSL/TLS Configuration

### Obtain SSL Certificate

```bash
# Replace with your domain
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

### Auto-renewal

```bash
# Test renewal
sudo certbot renew --dry-run

# Certbot will automatically set up renewal cron job
```

---

## Database Configuration

### Secure PostgreSQL

```bash
sudo -u postgres psql

# In PostgreSQL shell:
CREATE DATABASE trading_dashboard;
CREATE USER tradingbot WITH ENCRYPTED PASSWORD 'secure-password-here';
GRANT ALL PRIVILEGES ON DATABASE trading_dashboard TO tradingbot;
ALTER DATABASE trading_dashboard OWNER TO tradingbot;
\q
```

### Configure PostgreSQL

Edit `/etc/postgresql/15/main/postgresql.conf`:

```conf
# Connection Settings
listen_addresses = 'localhost'
max_connections = 100

# Memory Settings
shared_buffers = 256MB
effective_cache_size = 1GB
maintenance_work_mem = 64MB
work_mem = 4MB
```

Restart PostgreSQL:

```bash
sudo systemctl restart postgresql
```

---

## Environment Variables

### Backend Environment

Create `/opt/trading-dashboard/backend/.env`:

```env
# Database
DATABASE_URL=postgresql://tradingbot:secure-password@localhost:5432/trading_dashboard

# Redis
REDIS_URL=redis://localhost:6379

# Security - GENERATE A STRONG KEY!
SECRET_KEY=<generate-with: openssl rand -hex 32>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080

# Environment
ENVIRONMENT=production

# Upload Settings
MAX_UPLOAD_SIZE=5242880
UPLOAD_DIR=/opt/trading-dashboard/backend/uploads/avatars

# Hyperliquid API
HYPERLIQUID_API_URL=https://api.hyperliquid.xyz/info
HYPERLIQUID_RATE_LIMIT=20
CACHE_TTL=15
DATA_REFRESH_INTERVAL=15
```

### Frontend Environment

Create `/opt/trading-dashboard/frontend/.env.production`:

```env
NEXT_PUBLIC_API_URL=https://api.yourdomain.com
```

---

## Backend Deployment

### Clone Repository

```bash
sudo mkdir -p /opt/trading-dashboard
sudo chown $USER:$USER /opt/trading-dashboard
cd /opt/trading-dashboard
git clone <your-repo-url> .
```

### Setup Python Environment

```bash
cd /opt/trading-dashboard/backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn

# Create uploads directory
mkdir -p uploads/avatars
```

### Run Database Migrations

```bash
source venv/bin/activate
alembic upgrade head
```

### Create Initial User

```bash
python -m app.scripts.create_user
```

### Test Backend

```bash
# Test run
uvicorn app.main:app --host 0.0.0.0 --port 8000

# If successful, stop with Ctrl+C
```

---

## Frontend Deployment

### Build Frontend

```bash
cd /opt/trading-dashboard/frontend

# Install dependencies
npm ci

# Build for production
npm run build

# Test build
npm start

# If successful, stop with Ctrl+C
```

---

## Reverse Proxy (Nginx)

### Configure Nginx

Create `/etc/nginx/sites-available/trading-dashboard`:

```nginx
# Backend API
server {
    listen 80;
    server_name api.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name api.yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/api.yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.yourdomain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    client_max_body_size 10M;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 60s;
        proxy_read_timeout 60s;
    }

    location /uploads {
        alias /opt/trading-dashboard/backend/uploads;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}

# Frontend
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_cache_bypass $http_upgrade;
    }
}
```

### Enable Site

```bash
sudo ln -s /etc/nginx/sites-available/trading-dashboard /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

## Process Management

### Supervisor Configuration

#### Backend Service

Create `/etc/supervisor/conf.d/trading-backend.conf`:

```ini
[program:trading-backend]
directory=/opt/trading-dashboard/backend
command=/opt/trading-dashboard/backend/venv/bin/gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
user=www-data
autostart=true
autorestart=true
stopasgroup=true
killasgroup=true
stderr_logfile=/var/log/trading-backend.err.log
stdout_logfile=/var/log/trading-backend.out.log
environment=PATH="/opt/trading-dashboard/backend/venv/bin"
```

#### Frontend Service

Create `/etc/supervisor/conf.d/trading-frontend.conf`:

```ini
[program:trading-frontend]
directory=/opt/trading-dashboard/frontend
command=/usr/bin/npm start
user=www-data
autostart=true
autorestart=true
stopasgroup=true
killasgroup=true
stderr_logfile=/var/log/trading-frontend.err.log
stdout_logfile=/var/log/trading-frontend.out.log
environment=NODE_ENV="production"
```

### Start Services

```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start trading-backend
sudo supervisorctl start trading-frontend

# Check status
sudo supervisorctl status
```

---

## Monitoring

### Log Locations

```bash
# Application logs
/var/log/trading-backend.out.log
/var/log/trading-backend.err.log
/var/log/trading-frontend.out.log
/var/log/trading-frontend.err.log

# Nginx logs
/var/log/nginx/access.log
/var/log/nginx/error.log

# Supervisor logs
/var/log/supervisor/supervisord.log
```

### Monitoring Commands

```bash
# Watch backend logs
tail -f /var/log/trading-backend.out.log

# Watch nginx logs
tail -f /var/log/nginx/access.log

# Check service status
sudo supervisorctl status

# Check system resources
htop
df -h
free -h
```

### Health Checks

```bash
# Backend health
curl https://api.yourdomain.com/health

# Check processes
ps aux | grep gunicorn
ps aux | grep node
```

---

## Backups

### Database Backup Script

Create `/opt/trading-dashboard/scripts/backup-db.sh`:

```bash
#!/bin/bash

BACKUP_DIR="/opt/backups/trading-dashboard"
DATE=$(date +%Y%m%d_%H%M%S)
FILENAME="db_backup_$DATE.sql"

mkdir -p $BACKUP_DIR

# Backup database
pg_dump -U tradingbot trading_dashboard > "$BACKUP_DIR/$FILENAME"

# Compress backup
gzip "$BACKUP_DIR/$FILENAME"

# Delete backups older than 30 days
find $BACKUP_DIR -name "*.sql.gz" -mtime +30 -delete

echo "Backup completed: $FILENAME.gz"
```

Make executable:

```bash
chmod +x /opt/trading-dashboard/scripts/backup-db.sh
```

### Automated Backups

Add to crontab:

```bash
crontab -e

# Add this line for daily backups at 2 AM
0 2 * * * /opt/trading-dashboard/scripts/backup-db.sh
```

### Restore from Backup

```bash
# Decompress
gunzip backup_file.sql.gz

# Restore
psql -U tradingbot trading_dashboard < backup_file.sql
```

---

## Security Hardening

### Firewall Configuration

```bash
# Install UFW
sudo apt install ufw

# Allow SSH
sudo ufw allow OpenSSH

# Allow HTTP/HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Enable firewall
sudo ufw enable
sudo ufw status
```

### Fail2Ban

```bash
# Install fail2ban
sudo apt install fail2ban

# Configure
sudo cp /etc/fail2ban/jail.conf /etc/fail2ban/jail.local

# Edit /etc/fail2ban/jail.local
# Add nginx rules

# Start service
sudo systemctl enable fail2ban
sudo systemctl start fail2ban
```

### File Permissions

```bash
# Set correct ownership
sudo chown -R www-data:www-data /opt/trading-dashboard

# Set correct permissions
sudo chmod -R 755 /opt/trading-dashboard
sudo chmod 600 /opt/trading-dashboard/backend/.env
sudo chmod 600 /opt/trading-dashboard/frontend/.env.production
```

### PostgreSQL Security

Edit `/etc/postgresql/15/main/pg_hba.conf`:

```conf
# TYPE  DATABASE        USER            ADDRESS                 METHOD
local   all             postgres                                peer
local   all             all                                     peer
host    trading_dashboard tradingbot     127.0.0.1/32          md5
host    all             all             127.0.0.1/32            reject
```

### Redis Security

Edit `/etc/redis/redis.conf`:

```conf
bind 127.0.0.1
protected-mode yes
requirepass your-redis-password
```

Update backend .env:

```env
REDIS_URL=redis://:your-redis-password@localhost:6379
```

---

## Deployment Checklist

- [ ] Server provisioned and updated
- [ ] SSL certificates obtained
- [ ] Database created and secured
- [ ] Redis installed and configured
- [ ] Application code deployed
- [ ] Environment variables set
- [ ] Database migrations run
- [ ] Initial user created
- [ ] Frontend built
- [ ] Nginx configured and tested
- [ ] Supervisor services configured
- [ ] All services started and running
- [ ] Health checks passing
- [ ] Logs accessible and monitored
- [ ] Backups configured and tested
- [ ] Firewall configured
- [ ] Security hardening applied
- [ ] DNS records updated
- [ ] SSL certificate auto-renewal tested

---

## Maintenance

### Update Application

```bash
cd /opt/trading-dashboard

# Pull latest code
git pull

# Update backend
cd backend
source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
sudo supervisorctl restart trading-backend

# Update frontend
cd ../frontend
npm ci
npm run build
sudo supervisorctl restart trading-frontend
```

### Update Dependencies

```bash
# Backend
cd /opt/trading-dashboard/backend
source venv/bin/activate
pip list --outdated
pip install --upgrade <package-name>

# Frontend
cd /opt/trading-dashboard/frontend
npm outdated
npm update
```

### Database Maintenance

```bash
# Vacuum database
psql -U tradingbot -d trading_dashboard -c "VACUUM ANALYZE;"

# Check database size
psql -U tradingbot -d trading_dashboard -c "SELECT pg_size_pretty(pg_database_size('trading_dashboard'));"
```

---

## Troubleshooting Production Issues

### Service Won't Start

```bash
# Check logs
sudo supervisorctl tail -f trading-backend stderr
sudo supervisorctl tail -f trading-frontend stderr

# Check port conflicts
sudo lsof -i :8000
sudo lsof -i :3000

# Restart services
sudo supervisorctl restart all
```

### Database Connection Issues

```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Test connection
psql -U tradingbot -d trading_dashboard

# Check logs
sudo tail -f /var/log/postgresql/postgresql-15-main.log
```

### High CPU/Memory Usage

```bash
# Check resource usage
htop
free -h
df -h

# Check process details
ps aux --sort=-%mem | head -10
ps aux --sort=-%cpu | head -10

# Restart services if needed
sudo supervisorctl restart trading-backend
```

---

## Performance Optimization

### Database Optimization

```sql
-- Add indexes
CREATE INDEX idx_wallets_user_id ON wallets(user_id);
CREATE INDEX idx_wallets_address ON wallets(address);
CREATE INDEX idx_position_caches_wallet_id ON position_caches(wallet_id);
CREATE INDEX idx_position_caches_cached_at ON position_caches(cached_at);
```

### Redis Configuration

Edit `/etc/redis/redis.conf`:

```conf
maxmemory 256mb
maxmemory-policy allkeys-lru
```

### Nginx Caching

Add to nginx config:

```nginx
proxy_cache_path /var/cache/nginx levels=1:2 keys_zone=api_cache:10m max_size=100m;
proxy_cache_key "$scheme$request_method$host$request_uri";

location /api/ {
    proxy_cache api_cache;
    proxy_cache_valid 200 10s;
    # ... other proxy settings
}
```

---

## Disaster Recovery

### Complete System Restore

1. Provision new server
2. Install all dependencies
3. Restore database from backup
4. Deploy application code
5. Configure services
6. Update DNS records
7. Verify functionality

### RTO/RPO Targets

- **RTO (Recovery Time Objective)**: < 4 hours
- **RPO (Recovery Point Objective)**: < 24 hours (daily backups)

---

## Support

For production issues:
- Check logs first
- Verify all services are running
- Test database connectivity
- Check Hyperliquid API status
- Review recent changes

Emergency contacts:
- [Your contact information]
- [System administrator]
- [On-call support]

---

Last Updated: October 26, 2025

