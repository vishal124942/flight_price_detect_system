#!/bin/bash
# Linux Setup Script for Flight Price Monitor
# This script installs all dependencies needed to run the system on Linux (Ubuntu/Debian)

set -e

echo "🚀 Flight Price Monitor - Linux Setup"
echo "======================================"

# Check if running on Linux
if [[ "$OSTYPE" != "linux-gnu"* ]]; then
    echo "❌ This script is designed for Linux (Ubuntu/Debian)"
    echo "   For other platforms, use Docker instead"
    exit 1
fi

# Check for sudo privileges
if [[ $EUID -ne 0 ]]; then
   echo "❌ This script must be run with sudo privileges"
   echo "   Usage: sudo bash setup_linux.sh"
   exit 1
fi

echo ""
echo "📦 Step 1: Installing system dependencies..."
apt-get update
apt-get install -y --no-install-recommends \
    python3.11 \
    python3.11-venv \
    python3-pip \
    postgresql \
    redis-server \
    # Playwright browser dependencies
    wget \
    gnupg \
    ca-certificates \
    fonts-liberation \
    libappindicator3-1 \
    libasound2 \
    libatk-bridge2.0-0 \
    libatk1.0-0 \
    libcups2 \
    libdbus-1-3 \
    libgdk-pixbuf2.0-0 \
    libnspr4 \
    libnss3 \
    libx11-xcb1 \
    libxcomposite1 \
    libxdamage1 \
    libxrandr2 \
    xdg-utils \
    libgbm1 \
    libxshmfence1

echo ""
echo "✅ System dependencies installed"

echo ""
echo "🐍 Step 2: Setting up Python virtual environment..."
if [ ! -d "venv" ]; then
    python3.11 -m venv venv
fi
source venv/bin/activate

echo ""
echo "📚 Step 3: Installing Python packages..."
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "🌐 Step 4: Installing Playwright browsers..."
playwright install chromium --with-deps

echo ""
echo "🗄️  Step 5: Setting up PostgreSQL..."
if ! sudo -u postgres psql -lqt | cut -d \| -f 1 | grep -qw flightmonitor; then
    sudo -u postgres createdb flightmonitor
    echo "   ✅ Database 'flightmonitor' created"
else
    echo "   ℹ️  Database 'flightmonitor' already exists"
fi

echo ""
echo "🔴 Step 6: Starting Redis..."
systemctl start redis-server
systemctl enable redis-server
echo "   ✅ Redis started and enabled"

echo ""
echo "⚙️  Step 7: Running database migrations..."
source venv/bin/activate
alembic upgrade head

echo ""
echo "✅ Setup Complete!"
echo ""
echo "📋 Next Steps:"
echo "   1. Copy .env.example to .env:"
echo "      cp .env.example .env"
echo ""
echo "   2. Edit .env and add your API keys:"
echo "      nano .env"
echo ""
echo "   3. Start the API server:"
echo "      source venv/bin/activate"
echo "      uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
echo ""
echo "   4. In a new terminal, start Celery worker:"
echo "      source venv/bin/activate"
echo "      celery -A app.workers.celery_app worker --loglevel=info"
echo ""
echo "   5. In another terminal, start Celery beat:"
echo "      source venv/bin/activate"
echo "      celery -A app.workers.celery_app beat --loglevel=info"
echo ""
echo "🐧 System is now Linux-ready!"
