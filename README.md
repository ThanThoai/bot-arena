# Trading Dashboard - Hyperliquid Integration

A comprehensive single-user trading dashboard for monitoring Hyperliquid wallet performance with real-time updates.

## 🚀 Features

- **User Authentication**: Secure JWT-based authentication for single user
- **Profile Management**: Update username, avatar, and manage multiple wallet addresses
- **Real-time Dashboard**: P&L summary with 15-second data refresh
- **Wallet Analytics**: Detailed view of open/closed positions and historical P&L
- **Caching Layer**: Redis-based caching for optimal performance
- **Modern UI**: Clean, minimal design using shadcn/ui components

## 🏗️ Technology Stack

### Backend
- **FastAPI**: High-performance Python web framework
- **PostgreSQL**: Robust relational database
- **Redis**: In-memory caching and session storage
- **SQLAlchemy**: ORM for database operations
- **Alembic**: Database migration management
- **Hyperliquid API**: Trading data integration

### Frontend
- **Next.js 14**: React framework with App Router
- **TypeScript**: Type-safe development
- **shadcn/ui**: Beautiful, accessible component library
- **Tailwind CSS**: Utility-first styling
- **React Query**: Data fetching and caching
- **Recharts**: Data visualization

## 📋 Prerequisites

- Docker and Docker Compose (recommended)
- OR manually install:
  - Python 3.11+
  - Node.js 18+
  - PostgreSQL 15+
  - Redis 7+

## 🛠️ Quick Start with Docker

1. **Clone the repository**
```bash
cd /home/buithoai/Desktop/work/trading-bot
```

2. **Create environment file**
```bash
cp .env.example .env
# Edit .env and update SECRET_KEY and other configurations
```

3. **Start all services**
```bash
docker-compose up -d
```

4. **Run database migrations**
```bash
docker-compose exec backend alembic upgrade head
```

5. **Create initial user**
```bash
docker-compose exec backend python -m app.scripts.create_user
```

6. **Access the application**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

## 🔧 Manual Installation

### Backend Setup

1. **Navigate to backend directory**
```bash
cd backend
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up database**
```bash
# Make sure PostgreSQL and Redis are running
alembic upgrade head
```

5. **Create initial user**
```bash
python -m app.scripts.create_user
```

6. **Run the server**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

1. **Navigate to frontend directory**
```bash
cd frontend
```

2. **Install dependencies**
```bash
npm install
```

3. **Run development server**
```bash
npm run dev
```

## 📚 API Documentation

### Authentication Endpoints

#### POST `/api/auth/login`
Login with username and password.

**Request:**
```json
{
  "username": "admin",
  "password": "password123"
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer"
}
```

#### GET `/api/auth/me`
Get current user profile (requires authentication).

### User Endpoints

#### PUT `/api/users/profile`
Update user profile.

**Request:**
```json
{
  "username": "newusername"
}
```

#### POST `/api/users/avatar`
Upload avatar image (multipart/form-data).

### Wallet Endpoints

#### GET `/api/wallets`
Get all wallets for current user.

#### POST `/api/wallets`
Add a new wallet address.

**Request:**
```json
{
  "address": "0x1234...5678",
  "nickname": "Main Trading Wallet"
}
```

#### DELETE `/api/wallets/{wallet_id}`
Remove a wallet.

### Trading Data Endpoints

#### GET `/api/trading/dashboard`
Get P&L summary for all wallets.

#### GET `/api/trading/wallet/{wallet_id}/positions`
Get open and closed positions for a specific wallet.

#### GET `/api/trading/wallet/{wallet_id}/pnl-history`
Get historical P&L data for visualization.

## 🔌 Hyperliquid API Integration

### Available Endpoints

The application integrates with the following Hyperliquid API endpoints:

1. **User State**: `POST https://api.hyperliquid.xyz/info`
   - Retrieves account balance, margin info, and positions
   - Payload: `{"type": "clearinghouseState", "user": "0x..."}`

2. **User Fills**: `POST https://api.hyperliquid.xyz/info`
   - Retrieves trading history and closed positions
   - Payload: `{"type": "userFills", "user": "0x..."}`

3. **Meta and Asset Contexts**: `POST https://api.hyperliquid.xyz/info`
   - Retrieves market information for P&L calculations
   - Payload: `{"type": "meta"}` or `{"type": "assetCtx"}`

### Rate Limiting

- Hyperliquid has rate limits (typically 1200 requests per minute)
- The application implements:
  - Redis caching with 15-second TTL
  - Request throttling to prevent exceeding limits
  - Exponential backoff on rate limit errors

### Data Refresh Strategy

- **Real-time updates**: Every 15 seconds via background tasks
- **Cache strategy**: Redis stores latest data for instant retrieval
- **Fallback**: On API errors, serve cached data with staleness indicator

### Error Handling

The application handles the following scenarios:
- Network timeouts
- Rate limiting (429 errors)
- Invalid wallet addresses
- API service unavailability
- Data parsing errors

## 🎨 UI Components

### Dashboard Page
- Summary cards showing total P&L, realized/unrealized gains
- Wallet list with individual performance metrics
- Real-time update indicator
- Click wallet to view details

### Wallet Detail Page
- Open positions table with entry price, current price, P&L
- Closed positions history
- P&L chart (daily/weekly/monthly views)
- Position size and leverage information

### Profile Page
- Avatar upload with preview
- Username update form
- Wallet address management (add/remove)
- Success/error notifications

## 🔐 Security Considerations

1. **Authentication**: JWT tokens with secure secret key
2. **Password Hashing**: bcrypt with proper salt rounds
3. **Input Validation**: Pydantic models for all inputs
4. **SQL Injection Protection**: SQLAlchemy parameterized queries
5. **CORS**: Configured for frontend origin only
6. **Rate Limiting**: Prevents API abuse
7. **File Upload Validation**: File type and size restrictions

## 🐛 Troubleshooting

### Database Connection Issues
```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# View logs
docker-compose logs postgres

# Restart service
docker-compose restart postgres
```

### Redis Connection Issues
```bash
# Test Redis connection
redis-cli ping

# Clear Redis cache
docker-compose exec redis redis-cli FLUSHDB
```

### Frontend Build Issues
```bash
# Clear Next.js cache
cd frontend
rm -rf .next node_modules
npm install
npm run dev
```

### Migration Issues
```bash
# Reset database (WARNING: deletes all data)
docker-compose down -v
docker-compose up -d postgres
docker-compose exec backend alembic upgrade head
```

## 📊 Database Schema

### Users Table
- `id`: UUID primary key
- `username`: Unique username
- `email`: Email address
- `hashed_password`: bcrypt hashed password
- `avatar_url`: Path to avatar image
- `created_at`, `updated_at`: Timestamps

### Wallets Table
- `id`: UUID primary key
- `user_id`: Foreign key to users
- `address`: Hyperliquid wallet address
- `nickname`: Optional friendly name
- `created_at`: Timestamp

### Positions Cache Table
- `id`: UUID primary key
- `wallet_id`: Foreign key to wallets
- `position_data`: JSONB column storing position details
- `cached_at`: Cache timestamp

## 🚀 Production Deployment

### Environment Variables
Update `.env` with production values:
- Generate a strong `SECRET_KEY` (32+ characters)
- Use production database credentials
- Set `ENVIRONMENT=production`

### Database Backup
```bash
# Backup
docker-compose exec postgres pg_dump -U tradingbot trading_dashboard > backup.sql

# Restore
docker-compose exec -T postgres psql -U tradingbot trading_dashboard < backup.sql
```

### Performance Optimization
- Enable Redis persistence for production
- Configure PostgreSQL connection pooling
- Use CDN for static assets
- Enable Nginx reverse proxy with caching

## 📝 License

MIT License - see LICENSE file for details

## 🤝 Contributing

This is a single-user application, but contributions are welcome:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📧 Support

For issues and questions, please open a GitHub issue.

