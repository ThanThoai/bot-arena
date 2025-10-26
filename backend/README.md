# Trading Dashboard - Backend

FastAPI backend for the Trading Dashboard application.

## Quick Start

```bash
# With Docker
cd /home/buithoai/Desktop/work/trading-bot
docker-compose up -d backend

# Without Docker
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health Check: http://localhost:8000/health

## Project Structure

```
backend/
├── alembic/              # Database migrations
├── app/
│   ├── api/             # API endpoints
│   ├── core/            # Core functionality
│   ├── models/          # Database models
│   ├── schemas/         # Pydantic schemas
│   ├── services/        # Business logic
│   └── scripts/         # Utility scripts
├── uploads/             # File uploads
└── requirements.txt     # Dependencies
```

## Environment Variables

Copy `.env.example` to `.env` and configure:

```env
DATABASE_URL=postgresql://user:pass@localhost:5432/dbname
REDIS_URL=redis://localhost:6379
SECRET_KEY=your-secret-key-here
```

## Database Migrations

```bash
# Create migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Create User

```bash
python -m app.scripts.create_user
```

## Testing

```bash
pytest
```

## Technologies

- FastAPI 0.109+
- PostgreSQL 15+
- Redis 7+
- SQLAlchemy 2.0+
- Pydantic 2.5+
- JWT Authentication

For more details, see the main README.md

