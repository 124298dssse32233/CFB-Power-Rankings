#!/bin/bash

echo "🏈 CFB Power Index - Quick Start Setup"
echo "======================================"
echo ""

# Check for Docker
if command -v docker &> /dev/null && command -v docker-compose &> /dev/null; then
    echo "✅ Docker found - using Docker setup"
    echo ""
    echo "Starting services..."
    docker-compose up --build -d
    echo ""
    echo "✅ Services started!"
    echo ""
    echo "🌐 Frontend: http://localhost:3000"
    echo "🔌 Backend API: http://localhost:8000"
    echo "📚 API Docs: http://localhost:8000/docs"
    echo ""
    echo "To view logs: docker-compose logs -f"
    echo "To stop: docker-compose down"
    exit 0
fi

# Manual setup if no Docker
echo "⚠️  Docker not found - using manual setup"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.11+"
    exit 1
fi

echo "✅ Python found"

# Setup backend
echo ""
echo "📦 Setting up backend..."
cd backend

python3 -m venv venv
source venv/bin/activate

pip install -q -r requirements.txt

echo "✅ Backend dependencies installed"

# Fetch initial data
echo ""
echo "📊 Fetching initial data from CFBD..."
python -m app.services.cfbd_service --year 2025 &

BACKEND_PID=$!

# Setup frontend
echo ""
echo "📦 Setting up frontend..."
cd ../frontend

if ! command -v npm &> /dev/null; then
    echo "❌ npm not found. Please install Node.js 18+"
    exit 1
fi

npm install

echo "✅ Frontend dependencies installed"

# Wait for data fetch
wait $BACKEND_PID

echo ""
echo "🚀 Starting services..."
echo ""

# Start backend in background
cd ../backend
source venv/bin/activate
python main.py &

BACKEND_PID=$!

# Start frontend
cd ../frontend
npm run dev &

FRONTEND_PID=$!

echo ""
echo "✅ Services started!"
echo ""
echo "🌐 Frontend: http://localhost:3000"
echo "🔌 Backend API: http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for Ctrl+C
trap "kill $BACKEND_PID $FRONTEND_PID" EXIT

wait
