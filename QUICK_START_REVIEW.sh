#!/bin/bash

# Quick Start Script for Project Review
# This script helps you start both servers quickly

echo "🚀 Starting Clinical Interpretability Dashboard for Review..."
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if we're in the right directory
if [ ! -d "backend" ] || [ ! -d "frontend" ]; then
    echo "❌ Error: Please run this script from the project root directory"
    exit 1
fi

# Kill existing processes
echo -e "${YELLOW}Cleaning up existing processes...${NC}"
pkill -f "uvicorn app.main:app" 2>/dev/null
pkill -f "vite\|node.*dev" 2>/dev/null
sleep 2

# Start Backend
echo -e "${BLUE}Starting Backend Server...${NC}"
cd backend
python3 -m uvicorn app.main:app --reload --port 8000 --host 0.0.0.0 > ../backend.log 2>&1 &
BACKEND_PID=$!
cd ..

# Wait for backend to start
sleep 3

# Check if backend started successfully
if ps -p $BACKEND_PID > /dev/null; then
    echo -e "${GREEN}✅ Backend started (PID: $BACKEND_PID)${NC}"
    echo -e "   Backend URL: http://localhost:8000"
    echo -e "   API Docs: http://localhost:8000/docs"
else
    echo -e "${YELLOW}⚠️  Backend may have issues. Check backend.log${NC}"
fi

# Start Frontend
echo -e "${BLUE}Starting Frontend Server...${NC}"
cd frontend
npm run dev > ../frontend.log 2>&1 &
FRONTEND_PID=$!
cd ..

# Wait for frontend to start
sleep 5

# Check if frontend started successfully
if ps -p $FRONTEND_PID > /dev/null; then
    echo -e "${GREEN}✅ Frontend started (PID: $FRONTEND_PID)${NC}"
    echo -e "   Frontend URL: http://localhost:5173"
else
    echo -e "${YELLOW}⚠️  Frontend may have issues. Check frontend.log${NC}"
fi

echo ""
echo -e "${GREEN}════════════════════════════════════════════════${NC}"
echo -e "${GREEN}   🎯 Dashboard Ready for Review!${NC}"
echo -e "${GREEN}════════════════════════════════════════════════${NC}"
echo ""
echo "📊 Access Points:"
echo "   • Frontend: http://localhost:5173"
echo "   • Backend API: http://localhost:8000"
echo "   • API Docs: http://localhost:8000/docs"
echo "   • Health Check: http://localhost:8000/api/health"
echo ""
echo "📝 Logs:"
echo "   • Backend: backend.log"
echo "   • Frontend: frontend.log"
echo ""
echo "🛑 To stop servers:"
echo "   pkill -f 'uvicorn app.main:app'"
echo "   pkill -f 'vite\|node.*dev'"
echo ""
echo "📋 Pre-Demo Checklist:"
echo "   [ ] Test image upload"
echo "   [ ] Test explainability visualizations"
echo "   [ ] Test blood report upload"
echo "   [ ] Test correlation"
echo "   [ ] Have sample images ready"
echo "   [ ] Have sample reports ready"
echo ""

