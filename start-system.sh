#!/bin/bash
# Script to start the entire Caring Hospital Hub system
# Usage: ./start-system.sh

echo "======================================"
echo "Caring Hospital Hub - System Startup"
echo "======================================"
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if running on Windows
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" || "$OSTYPE" == "win32" ]]; then
    IS_WINDOWS=true
else
    IS_WINDOWS=false
fi

# Start Backend
echo -e "${BLUE}Starting Backend (FastAPI)...${NC}"
cd backend

if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python -m venv venv
fi

if [ "$IS_WINDOWS" = true ]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

pip install -q -r requirements.txt

echo -e "${GREEN}✓ Backend starting on http://localhost:8000${NC}"
echo "  - API: http://localhost:8000"
echo "  - Swagger Docs: http://localhost:8000/docs"
echo "  - ReDoc: http://localhost:8000/redoc"
echo ""

# Start backend in background
python -m uvicorn main:app --reload --port 8000 > backend.log 2>&1 &
BACKEND_PID=$!

sleep 2

# Start Frontend
echo -e "${BLUE}Starting Frontend (React + Vite)...${NC}"
cd ../frontend

if [ ! -d "node_modules" ]; then
    echo "Installing dependencies..."
    npm install -q
fi

echo -e "${GREEN}✓ Frontend starting on http://localhost:8081${NC}"
echo ""

# Start frontend
npm run dev > frontend.log 2>&1 &
FRONTEND_PID=$!

sleep 3

echo ""
echo -e "${GREEN}======================================"
echo "✓ System Started Successfully!"
echo "======================================${NC}"
echo ""
echo -e "${YELLOW}Access the application:${NC}"
echo "  Frontend: http://localhost:8081"
echo ""
echo -e "${YELLOW}API Documentation:${NC}"
echo "  Swagger: http://localhost:8000/docs"
echo "  ReDoc: http://localhost:8000/redoc"
echo ""
echo -e "${YELLOW}Backend: http://localhost:8000${NC}"
echo ""
echo -e "${YELLOW}Backend PID: $BACKEND_PID${NC}"
echo -e "${YELLOW}Frontend PID: $FRONTEND_PID${NC}"
echo ""
echo -e "${YELLOW}To stop the servers:${NC}"
echo "  Press Ctrl+C in each terminal, or:"
echo "  kill $BACKEND_PID  # Kill backend"
echo "  kill $FRONTEND_PID # Kill frontend"
echo ""
echo -e "${YELLOW}Logs:${NC}"
echo "  Backend: backend/backend.log"
echo "  Frontend: frontend/frontend.log"
echo ""

# Keep script running
wait
