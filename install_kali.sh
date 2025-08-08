#!/bin/bash

echo "🔥 DeathSec WiFi Mapper 2.0 - Kali Linux Setup 🔥"
echo "=================================================="

# Update system
echo "📦 Updating system..."
sudo apt update && sudo apt upgrade -y

# Install dependencies
echo "📦 Installing dependencies..."
sudo apt install -y python3 python3-pip wireless-tools aircrack-ng

# Install Python packages
echo "📦 Installing Python packages..."
pip3 install scapy flask requests sqlite3

# Create directories
mkdir -p data logs exports config templates static

# Set permissions
chmod +x *.py
chmod +x *.sh

echo "✅ Kali Linux setup complete!"
echo "🚀 Run: sudo python3 collector_kali.py"
