# Project Structure

Complete overview of the Trading Dashboard project structure.

```
trading-bot/
├── backend/                          # FastAPI backend application
│   ├── alembic/                      # Database migrations
│   │   ├── versions/                 # Migration files
│   │   │   └── 001_initial_migration.py
│   │   ├── env.py                    # Alembic environment config
│   │   └── script.py.mako            # Migration template
│   ├── app/                          # Main application package
│   │   ├── api/                      # API route handlers
│   │   │   ├── __init__.py
│   │   │   ├── auth.py               # Authentication endpoints
│   │   │   ├── users.py              # User management endpoints
│   │   │   ├── wallets.py            # Wallet management endpoints
│   │   │   └── trading.py            # Trading data endpoints
│   │   ├── core/                     # Core functionality
│   │   │   ├── config.py             # Application configuration
│   │   │   ├── database.py           # Database connection & session
│   │   │   ├── redis_client.py       # Redis client wrapper
│   │   │   └── security.py           # JWT & password hashing
│   │   ├── models/                   # SQLAlchemy models
│   │   │   ├── __init__.py
│   │   │   ├── user.py               # User model
│   │   │   ├── wallet.py             # Wallet model
│   │   │   └── position_cache.py     # Position cache model
│   │   ├── schemas/                  # Pydantic schemas
│   │   │   ├── __init__.py
│   │   │   ├── user.py               # User schemas
│   │   │   ├── wallet.py             # Wallet schemas
│   │   │   └── trading.py            # Trading data schemas
│   │   ├── services/                 # Business logic services
│   │   │   ├── __init__.py
│   │   │   ├── hyperliquid.py        # Hyperliquid API integration
│   │   │   ├── user_service.py       # User management logic
│   │   │   ├── wallet_service.py     # Wallet management logic
│   │   │   └── background_tasks.py   # Background task scheduler
│   │   ├── scripts/                  # Utility scripts
│   │   │   └── create_user.py        # User creation script
│   │   └── main.py                   # FastAPI application entry point
│   ├── uploads/                      # User uploaded files
│   │   └── avatars/                  # User avatar images
│   ├── alembic.ini                   # Alembic configuration
│   ├── Dockerfile                    # Backend Docker image
│   ├── requirements.txt              # Python dependencies
│   └── .env.example                  # Environment variables template
│
├── frontend/                         # Next.js frontend application
│   ├── app/                          # Next.js app directory
│   │   ├── dashboard/                # Dashboard page
│   │   │   └── page.tsx
│   │   ├── login/                    # Login page
│   │   │   └── page.tsx
│   │   ├── profile/                  # Profile page
│   │   │   └── page.tsx
│   │   ├── wallet/                   # Wallet detail pages
│   │   │   └── [id]/                 # Dynamic route
│   │   │       └── page.tsx
│   │   ├── globals.css               # Global styles
│   │   ├── layout.tsx                # Root layout
│   │   ├── page.tsx                  # Home page (redirects)
│   │   └── providers.tsx             # React Query provider
│   ├── components/                   # React components
│   │   ├── ui/                       # shadcn/ui components
│   │   │   ├── button.tsx
│   │   │   ├── card.tsx
│   │   │   ├── input.tsx
│   │   │   ├── label.tsx
│   │   │   ├── toast.tsx
│   │   │   ├── toaster.tsx
│   │   │   └── use-toast.ts
│   │   └── navbar.tsx                # Navigation bar component
│   ├── lib/                          # Utility functions
│   │   ├── api.ts                    # API client & types
│   │   ├── store.ts                  # Zustand state management
│   │   └── utils.ts                  # Helper functions
│   ├── public/                       # Static assets
│   ├── Dockerfile                    # Frontend Docker image
│   ├── next.config.js                # Next.js configuration
│   ├── package.json                  # Node.js dependencies
│   ├── postcss.config.js             # PostCSS configuration
│   ├── tailwind.config.ts            # Tailwind CSS configuration
│   └── tsconfig.json                 # TypeScript configuration
│
├── scripts/                          # Utility scripts
│   └── quick-start.sh                # Quick start script
│
├── docker-compose.yml                # Docker Compose configuration
├── .env.example                      # Environment variables template
├── .gitignore                        # Git ignore rules
├── README.md                         # Project overview
├── SETUP.md                          # Setup instructions
├── API_DOCUMENTATION.md              # API reference
├── DEPLOYMENT.md                     # Production deployment guide
└── PROJECT_STRUCTURE.md              # This file
```

---

## Key Files Explanation

### Backend

#### `backend/app/main.py`
- FastAPI application entry point
- Configures CORS, static files, and API routers
- Implements lifespan events for startup/shutdown
- Background task initialization

#### `backend/app/core/config.py`
- Centralized configuration using Pydantic Settings
- Environment variable management
- Application settings and constants

#### `backend/app/core/database.py`
- SQLAlchemy async engine setup
- Database session management
- Database initialization

#### `backend/app/core/security.py`
- JWT token creation and validation
- Password hashing with bcrypt
- User authentication dependency

#### `backend/app/services/hyperliquid.py`
- Hyperliquid API integration
- Rate limiting and caching
- P&L calculations
- Position and fill data retrieval

#### `backend/app/services/background_tasks.py`
- APScheduler configuration
- Periodic data refresh (every 15 seconds)
- Cache cleanup tasks

#### `backend/alembic/versions/001_initial_migration.py`
- Initial database schema
- Creates users, wallets, and position_caches tables

### Frontend

#### `frontend/app/layout.tsx`
- Root layout component
- React Query provider setup
- Global styles and fonts
- Toast notifications

#### `frontend/app/dashboard/page.tsx`
- Main dashboard view
- Displays all wallets and P&L summary
- Real-time data updates every 15 seconds
- Navigation to wallet details

#### `frontend/app/wallet/[id]/page.tsx`
- Wallet detail view
- Open positions table
- Recent fills/trading history
- Account state information

#### `frontend/app/profile/page.tsx`
- User profile management
- Avatar upload
- Wallet address management
- Add/remove wallets

#### `frontend/lib/api.ts`
- Axios HTTP client configuration
- API endpoint functions
- TypeScript type definitions
- Request/response interceptors

#### `frontend/lib/store.ts`
- Zustand state management
- Authentication state
- Token storage

#### `frontend/lib/utils.ts`
- Utility functions
- Currency formatting
- Date formatting
- P&L color coding

#### `frontend/components/ui/`
- shadcn/ui component library
- Pre-built, accessible components
- Consistent design system
- Tailwind CSS styling

### Configuration

#### `docker-compose.yml`
- Multi-container orchestration
- PostgreSQL, Redis, Backend, Frontend services
- Volume management
- Health checks
- Environment variable injection

#### `.env.example`
- Template for environment variables
- Database credentials
- API configurations
- Security settings

### Documentation

#### `README.md`
- Project overview
- Feature list
- Quick start guide
- Technology stack

#### `SETUP.md`
- Detailed setup instructions
- Docker and manual installation
- Troubleshooting guide
- Configuration details

#### `API_DOCUMENTATION.md`
- Complete API reference
- Request/response examples
- Authentication details
- Error handling

#### `DEPLOYMENT.md`
- Production deployment guide
- Server setup
- SSL configuration
- Security hardening
- Monitoring and backups

---

## Technology Stack

### Backend
- **FastAPI**: Modern Python web framework
- **PostgreSQL**: Relational database
- **Redis**: In-memory cache
- **SQLAlchemy**: ORM for database operations
- **Alembic**: Database migration tool
- **Pydantic**: Data validation
- **JWT**: Authentication tokens
- **httpx**: Async HTTP client
- **APScheduler**: Background task scheduling

### Frontend
- **Next.js 14**: React framework with App Router
- **TypeScript**: Type-safe JavaScript
- **Tailwind CSS**: Utility-first CSS
- **shadcn/ui**: Component library
- **React Query**: Data fetching and caching
- **Zustand**: State management
- **Axios**: HTTP client
- **Recharts**: Data visualization

### DevOps
- **Docker**: Containerization
- **Docker Compose**: Multi-container orchestration
- **Nginx**: Reverse proxy
- **Supervisor**: Process management
- **Certbot**: SSL certificates

---

## Data Flow

### Authentication Flow
```
User Login → POST /api/auth/login → JWT Token → Store in localStorage
↓
Protected Routes → Include Token in Headers → Backend Validates → Return Data
```

### Dashboard Data Flow
```
1. User visits Dashboard
2. Frontend requests /api/trading/dashboard
3. Backend checks Redis cache (15s TTL)
4. If cache miss:
   - Fetch data from Hyperliquid API
   - Calculate P&L for each wallet
   - Store in Redis cache
5. Return dashboard data
6. Frontend displays and auto-refreshes every 15s
```

### Background Task Flow
```
Every 15 seconds:
1. Background task triggers
2. For each user's wallets:
   - Fetch data from Hyperliquid
   - Update Redis cache
3. Clear stale dashboard caches
4. Log completion
```

---

## Database Schema

### users
- id (UUID, PK)
- username (String, Unique)
- email (String, Unique, Nullable)
- hashed_password (String)
- avatar_url (String, Nullable)
- created_at (DateTime)
- updated_at (DateTime)

### wallets
- id (UUID, PK)
- user_id (UUID, FK → users.id)
- address (String)
- nickname (String, Nullable)
- created_at (DateTime)

### position_caches
- id (UUID, PK)
- wallet_id (UUID, FK → wallets.id)
- position_data (JSONB)
- cached_at (DateTime)

**Relationships:**
- User → Wallets (One-to-Many)
- Wallet → Position Caches (One-to-Many)

---

## API Endpoints Summary

### Authentication
- `POST /api/auth/login` - Login
- `GET /api/auth/me` - Get current user

### Users
- `PUT /api/users/profile` - Update profile
- `POST /api/users/avatar` - Upload avatar
- `DELETE /api/users/avatar` - Delete avatar

### Wallets
- `GET /api/wallets` - List wallets
- `POST /api/wallets` - Add wallet
- `GET /api/wallets/{id}` - Get wallet
- `PUT /api/wallets/{id}` - Update wallet
- `DELETE /api/wallets/{id}` - Delete wallet

### Trading
- `GET /api/trading/dashboard` - Dashboard summary
- `GET /api/trading/wallet/{id}` - Wallet details

### Utility
- `GET /` - API info
- `GET /health` - Health check
- `GET /docs` - Swagger UI

---

## Environment Variables

### Critical Variables
- `SECRET_KEY`: JWT signing key (must be secure in production)
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `NEXT_PUBLIC_API_URL`: Backend API URL for frontend

### Optional Variables
- `ENVIRONMENT`: development/production
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Token expiry
- `MAX_UPLOAD_SIZE`: Avatar size limit
- `HYPERLIQUID_RATE_LIMIT`: API rate limit
- `CACHE_TTL`: Cache time-to-live
- `DATA_REFRESH_INTERVAL`: Background task interval

---

## Port Allocation

- **3000**: Frontend (Next.js)
- **8000**: Backend (FastAPI)
- **5432**: PostgreSQL
- **6379**: Redis

---

## File Size Reference

### Backend
- Total: ~50 files
- Python code: ~15 files
- Configuration: ~5 files
- Dependencies: ~30 packages

### Frontend
- Total: ~25 files
- TypeScript/TSX: ~15 files
- Configuration: ~5 files
- Dependencies: ~40 packages

---

## Development Workflow

1. **Setup**: Run `scripts/quick-start.sh`
2. **Create User**: `docker-compose exec backend python -m app.scripts.create_user`
3. **Development**: Code changes auto-reload
4. **Testing**: Access frontend at http://localhost:3000
5. **Logs**: `docker-compose logs -f`
6. **Database**: `docker-compose exec postgres psql -U tradingbot trading_dashboard`
7. **Shell**: `docker-compose exec backend bash`

---

## Best Practices Implemented

✅ Async/await for I/O operations  
✅ Database connection pooling  
✅ Redis caching layer  
✅ JWT authentication  
✅ Password hashing  
✅ Input validation  
✅ Error handling  
✅ Rate limiting  
✅ CORS configuration  
✅ Environment-based config  
✅ Docker containerization  
✅ Type safety (TypeScript, Pydantic)  
✅ Responsive design  
✅ Real-time updates  
✅ Clean code organization  
✅ Comprehensive documentation  

---

## Next Development Steps

Potential enhancements:
- WebSocket support for real-time updates
- Historical P&L charts
- Advanced filtering and sorting
- Export data to CSV/PDF
- Multi-user support with roles
- Email notifications
- Mobile app (React Native)
- Performance analytics
- Trading alerts
- Strategy backtesting

---

For detailed information about any component, refer to the inline documentation in the source code or the relevant documentation files.

