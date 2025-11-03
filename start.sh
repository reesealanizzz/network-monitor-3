#!/bin/bash

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  Network Anomaly Detection System${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    echo -e "${YELLOW}Shutting down servers...${NC}"
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null
        echo -e "${GREEN}✓ Backend stopped${NC}"
    fi
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null
        echo -e "${GREEN}✓ Frontend stopped${NC}"
    fi
    # Kill any remaining processes on the ports
    lsof -ti:5050 | xargs kill -9 2>/dev/null
    lsof -ti:3000 | xargs kill -9 2>/dev/null
    echo -e "${GREEN}✓ All processes cleaned up${NC}"
    exit 0
}

# Trap Ctrl+C and call cleanup
trap cleanup SIGINT SIGTERM

# Check if backend directory exists
if [ ! -d "backend" ]; then
    echo -e "${RED}Error: backend directory not found${NC}"
    echo "Please run this script from the network-monitor-3 directory"
    exit 1
fi

# Check if frontend directory exists
if [ ! -d "frontend" ]; then
    echo -e "${RED}Error: frontend directory not found${NC}"
    echo "Please run this script from the network-monitor-3 directory"
    exit 1
fi

# Kill any existing processes on ports 5050 and 3000
echo -e "${YELLOW}Checking for existing processes...${NC}"
if lsof -ti:5050 >/dev/null 2>&1; then
    echo -e "${YELLOW}Killing existing process on port 5050...${NC}"
    lsof -ti:5050 | xargs kill -9 2>/dev/null
fi
if lsof -ti:3000 >/dev/null 2>&1; then
    echo -e "${YELLOW}Killing existing process on port 3000...${NC}"
    lsof -ti:3000 | xargs kill -9 2>/dev/null
fi
sleep 1

# Start backend server
echo ""
echo -e "${BLUE}Starting backend server...${NC}"
cd backend
python3 network_monitor.py > ../backend.log 2>&1 &
BACKEND_PID=$!
cd ..

# Wait for backend to start
echo -e "${YELLOW}Waiting for backend to initialize...${NC}"
sleep 3

# Check if backend started successfully
if ! ps -p $BACKEND_PID > /dev/null; then
    echo -e "${RED}✗ Backend failed to start${NC}"
    echo "Check backend.log for errors"
    exit 1
fi

# Check if backend is responding
if curl -s http://localhost:5050/api/health > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Backend running on http://localhost:5050${NC}"
else
    echo -e "${YELLOW}⚠ Backend started but may still be initializing...${NC}"
fi

# Start frontend server
echo ""
echo -e "${BLUE}Starting frontend server...${NC}"
cd frontend

# Set environment variable to prevent browser from opening automatically
export BROWSER=none
npm start > ../frontend.log 2>&1 &
FRONTEND_PID=$!
cd ..

# Wait for frontend to start
echo -e "${YELLOW}Waiting for frontend to initialize...${NC}"
sleep 5

# Check if frontend started successfully
if ! ps -p $FRONTEND_PID > /dev/null; then
    echo -e "${RED}✗ Frontend failed to start${NC}"
    echo "Check frontend.log for errors"
    cleanup
    exit 1
fi

echo -e "${GREEN}✓ Frontend running on http://localhost:3000${NC}"

# Display status
echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  🚀 System Ready!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${BLUE}📊 Monitor Tab:${NC}     http://localhost:3000"
echo -e "${BLUE}🛡️  Security Tab:${NC}    http://localhost:3000 (click Security)"
echo -e "${BLUE}🔧 Backend API:${NC}     http://localhost:5050"
echo ""
echo -e "${YELLOW}Logs:${NC}"
echo -e "  Backend:  tail -f backend.log"
echo -e "  Frontend: tail -f frontend.log"
echo ""
echo -e "${YELLOW}Press Ctrl+C to stop all servers${NC}"
echo ""

# Wait a moment then open browser
sleep 2
echo -e "${BLUE}Opening browser...${NC}"

# Open browser based on OS
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    open http://localhost:3000
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux
    if command -v xdg-open > /dev/null; then
        xdg-open http://localhost:3000
    elif command -v gnome-open > /dev/null; then
        gnome-open http://localhost:3000
    fi
elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
    # Windows
    start http://localhost:3000
fi

echo -e "${GREEN}✓ Browser opened${NC}"
echo ""

# Keep script running and show real-time status
echo -e "${BLUE}System Status:${NC}"
echo "────────────────────────────────────────"

# Wait for user to press Ctrl+C
while true; do
    # Check if processes are still running
    if ! ps -p $BACKEND_PID > /dev/null; then
        echo -e "${RED}✗ Backend process died unexpectedly${NC}"
        cleanup
        exit 1
    fi
    if ! ps -p $FRONTEND_PID > /dev/null; then
        echo -e "${RED}✗ Frontend process died unexpectedly${NC}"
        cleanup
        exit 1
    fi

    sleep 5
done
