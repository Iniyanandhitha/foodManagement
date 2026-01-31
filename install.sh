#!/bin/bash

# ============================================================================
# INSTALLATION SCRIPT - Smart Cafeteria Food Waste Management System
# ============================================================================
# This script installs all required dependencies for the project
# ============================================================================

set -e

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$PROJECT_DIR"

echo "╔════════════════════════════════════════════════════════════════════╗"
echo "║                                                                    ║"
echo "║     🎓 SMART CAFETERIA - DEPENDENCY INSTALLATION                  ║"
echo "║                                                                    ║"
echo "╚════════════════════════════════════════════════════════════════════╝"
echo ""

# Check Python
echo "🔍 Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 not found! Please install Python 3.8 or higher"
    exit 1
fi
echo "✅ Python: $(python3 --version)"

# Check Node.js
echo "🔍 Checking Node.js installation..."
if ! command -v node &> /dev/null; then
    echo "❌ Node.js not found! Please install Node.js 18 or higher"
    exit 1
fi
echo "✅ Node.js: $(node --version)"
echo ""

# ============================================================================
# Python Backend Setup
# ============================================================================
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🐍 STEP 1: Setting Up Python Environment"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Create virtual environment
if [ -d "venv" ]; then
    echo "✅ Virtual environment already exists"
else
    echo "📦 Creating Python virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi

# Activate virtual environment and install packages
echo "📥 Installing Python packages..."
./venv/bin/pip install --upgrade pip > /dev/null 2>&1
./venv/bin/pip install flask flask-cors pandas numpy scikit-learn python-dateutil pytz

if [ $? -eq 0 ]; then
    echo "✅ Python packages installed successfully"
else
    echo "⚠️  Some Python packages may have issues, but core packages are installed"
fi

echo ""

# ============================================================================
# Frontend Setup
# ============================================================================
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📦 STEP 2: Setting Up Frontend"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

cd frontend

if [ -d "node_modules" ]; then
    echo "✅ Node modules already installed"
else
    echo "📥 Installing Node.js packages (this may take 2-3 minutes)..."
    npm install --silent 2>/dev/null || npm install
    
    if [ $? -eq 0 ]; then
        echo "✅ Frontend packages installed successfully"
    else
        echo "❌ Failed to install frontend packages"
        exit 1
    fi
fi

cd ..

echo ""

# ============================================================================
# Create logs directory
# ============================================================================
echo "📁 Creating logs directory..."
mkdir -p logs
echo "✅ Logs directory ready"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✨ INSTALLATION COMPLETE!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "✅ All dependencies installed successfully!"
echo ""
echo "📦 Installed Components:"
echo "   • Python virtual environment (venv/)"
echo "   • Flask ML Backend"
echo "   • Next.js Frontend"
echo "   • All required packages"
echo ""
echo "🚀 Next Step: Run the application"
echo "   ./start.sh"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
