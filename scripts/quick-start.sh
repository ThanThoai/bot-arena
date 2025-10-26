#!/bin/bash

# Trading Dashboard Quick Start Script
# This script helps you get started quickly with Docker

set -e

echo "===================================="
echo "Trading Dashboard - Quick Start"
echo "===================================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    echo "Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    echo "Visit: https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✓ Docker is installed"
echo "✓ Docker Compose is installed"
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    
    # Generate a secure secret key
    SECRET_KEY=$(openssl rand -hex 32)
    
    # Update .env with generated secret key
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        sed -i '' "s|SECRET_KEY=.*|SECRET_KEY=${SECRET_KEY}|g" .env
    else
        # Linux
        sed -i "s|SECRET_KEY=.*|SECRET_KEY=${SECRET_KEY}|g" .env
    fi
    
    echo "✓ .env file created with secure SECRET_KEY"
    echo ""
else
    echo "✓ .env file already exists"
    echo ""
fi

# Start services
echo "Starting Docker containers..."
docker-compose up -d

echo ""
echo "Waiting for services to be ready..."
sleep 10

# Run database migrations
echo ""
echo "Running database migrations..."
docker-compose exec -T backend alembic upgrade head

echo ""
echo "===================================="
echo "✓ Setup complete!"
echo "===================================="
echo ""
echo "Next steps:"
echo "1. Create a user account:"
echo "   docker-compose exec backend python -m app.scripts.create_user"
echo ""
echo "2. Access the application:"
echo "   Frontend: http://localhost:3000"
echo "   Backend API: http://localhost:8000"
echo "   API Docs: http://localhost:8000/docs"
echo ""
echo "3. View logs:"
echo "   docker-compose logs -f"
echo ""
echo "4. Stop the application:"
echo "   docker-compose down"
echo ""
echo "For more information, see README.md and SETUP.md"
echo ""

