#!/bin/bash

# Reddit PumpFun Bot Installation Script for Linux
# This script installs the bot as a systemd service

set -e

echo "🚀 Installing Reddit PumpFun Bot..."

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "❌ Please run as root (use sudo)"
    exit 1
fi

# Get the directory where the script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BOT_DIR="$SCRIPT_DIR"

echo "📁 Bot directory: $BOT_DIR"

# Update system packages
echo "📦 Updating system packages..."
apt-get update -y

# Install Python 3.8+ and pip
echo "🐍 Installing Python and pip..."
apt-get install -y python3 python3-pip python3-venv python3-dev

# Install Node.js 18+
echo "📦 Installing Node.js..."
curl -fsSL https://deb.nodesource.com/setup_18.x | bash -
apt-get install -y nodejs

# Install system dependencies
echo "🔧 Installing system dependencies..."
apt-get install -y build-essential libssl-dev libffi-dev

# Create bot user
echo "👤 Creating bot user..."
if ! id "reddit-pump-bot" &>/dev/null; then
    useradd -r -s /bin/false -d "$BOT_DIR" reddit-pump-bot
fi

# Set up Python virtual environment
echo "🐍 Setting up Python virtual environment..."
cd "$BOT_DIR"
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Install Node.js dependencies
echo "📦 Installing Node.js dependencies..."
npm install
npm run build

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p "$BOT_DIR/wallets"
mkdir -p "$BOT_DIR/images"
mkdir -p "$BOT_DIR/logs"
mkdir -p "$BOT_DIR/temp"

# Set permissions
echo "🔐 Setting permissions..."
chown -R reddit-pump-bot:reddit-pump-bot "$BOT_DIR"
chmod +x "$BOT_DIR/install-linux.sh"

# Create systemd service
echo "⚙️ Creating systemd service..."
cat > /etc/systemd/system/reddit-pump-bot.service << EOF
[Unit]
Description=Reddit PumpFun Bot
After=network.target

[Service]
Type=simple
User=reddit-pump-bot
WorkingDirectory=$BOT_DIR
Environment=PATH=$BOT_DIR/venv/bin
ExecStart=$BOT_DIR/venv/bin/python $BOT_DIR/src/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Reload systemd and enable service
echo "🔄 Reloading systemd..."
systemctl daemon-reload
systemctl enable reddit-pump-bot

# Create environment file template
echo "📝 Creating environment file template..."
if [ ! -f "$BOT_DIR/config/.env" ]; then
    cp "$BOT_DIR/config/env.example" "$BOT_DIR/config/.env"
    chown reddit-pump-bot:reddit-pump-bot "$BOT_DIR/config/.env"
    chmod 600 "$BOT_DIR/config/.env"
fi

echo "✅ Installation complete!"
echo ""
echo "📋 Next steps:"
echo "1. Edit your API credentials:"
echo "   nano $BOT_DIR/config/.env"
echo ""
echo "2. Start the bot:"
echo "   systemctl start reddit-pump-bot"
echo ""
echo "3. Check status:"
echo "   systemctl status reddit-pump-bot"
echo ""
echo "4. View logs:"
echo "   journalctl -u reddit-pump-bot -f"
echo ""
echo "5. Stop the bot:"
echo "   systemctl stop reddit-pump-bot"
echo ""
echo "🎉 Reddit PumpFun Bot is ready to go!"
