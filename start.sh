#!/bin/bash

# ============================================================================
# START SCRIPT - Smart Cafeteria Food Waste Management System
# ============================================================================
# This script starts both the backend API and frontend web server
# ============================================================================

set -e

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$PROJECT_DIR"

echo "╔════════════════════════════════════════════════════════════════════╗"
echo "║                                                                    ║"
echo "║     🚀 SMART CAFETERIA - STARTING SERVICES                        ║"
echo "║                                                                    ║"
echo "╚════════════════════════════════════════════════════════════════════╝"
echo ""

# Check if dependencies are installed
if [ ! -d "venv" ] || [ ! -d "frontend/node_modules" ]; then
    echo "⚠️  Dependencies not installed!"
    echo ""
    echo "Please run the installation script first:"
    echo "   ./install.sh"
    echo ""
    exit 1
fi

# Create logs directory if it doesn't exist
mkdir -p logs

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Stopping all services..."
    kill $(jobs -p) 2>/dev/null || true
    echo "✅ All services stopped. Goodbye!"
    exit 0
}

trap cleanup SIGINT SIGTERM

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🤖 STEP 1: Starting ML Backend API"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Start Flask ML API in background
echo "🐍 Starting Flask API server on port 5000..."
./venv/bin/python ml_api_server.py > logs/api.log 2>&1 &
API_PID=$!

# Wait for API to start
sleep 3

# Check if API started successfully
if ps -p $API_PID > /dev/null; then
    echo "✅ ML Backend API running (PID: $API_PID)"
    echo "   📍 http://localhost:5000"
else
    echo "❌ Failed to start ML Backend API"
    echo "   📄 Check logs/api.log for details"
    exit 1
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🎨 STEP 2: Starting Web Frontend"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Start Next.js Frontend in background
cd frontend
echo "⚡ Starting Next.js development server on port 3000..."
npm run dev > ../logs/frontend.log 2>&1 &
FRONTEND_PID=$!
cd ..

# Wait for frontend to start
sleep 5

# Check if frontend started successfully
if ps -p $FRONTEND_PID > /dev/null; then
    echo "✅ Web Frontend running (PID: $FRONTEND_PID)"
    echo "   📍 http://localhost:3000"
else
    echo "❌ Failed to start Web Frontend"
    echo "   📄 Check logs/frontend.log for details"
    kill $API_PID 2>/dev/null
    exit 1
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✨ SYSTEM READY!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "🌐 Open in your browser:"
echo "   👉 http://localhost:3000"
echo ""
echo "📡 Services Running:"
echo "   ✅ ML Backend API  → http://localhost:5000"
echo "   ✅ Web Frontend    → http://localhost:3000"
echo ""
echo "🎓 For College Demo:"
echo "   1. Open http://localhost:3000 in your browser"
echo "   2. Fill the prediction form with test data"
echo "   3. Submit to see AI predictions"
echo "   4. Show waste reduction analytics (40-60%)"
echo "   5. Demonstrate environmental impact savings"
echo ""
echo "📊 Test Scenarios:"
echo "   • Normal Day:  Sunny weather, No events"
echo "   • Rainy Day:   Rainy weather → 15% less crowd"
echo "   • Festival:    Festival event → 25% more crowd"
echo "   • Holiday:     Check holiday → 15% less crowd"
echo ""
echo "📂 Logs:"
echo "   • Backend:  logs/api.log"
echo "   • Frontend: logs/frontend.log"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "💡 Press Ctrl+C to stop all services"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Wait for user interrupt
wait
