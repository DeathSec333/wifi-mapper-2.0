#!/bin/bash

clear
echo "🔥 DeathSec WiFi Mapper 2.0 - Kali Linux Edition 🔥"
echo "===================================================="

check_root() {
    if [[ $EUID -ne 0 ]]; then
        echo "⚠️  This script requires root privileges for WiFi scanning"
        echo "🚀 Run: sudo ./kali_wifi_mapper.sh"
        exit 1
    fi
}

show_menu() {
    echo ""
    echo "🎯 Select an option:"
    echo "1. 🔍 Single WiFi Scan"
    echo "2. 🔄 Monitor Mode Scan"
    echo "3. 📊 View Statistics"
    echo "4. 🗺️  Network Analysis"
    echo "5. 📤 Export Data"
    echo "6. 🌐 Web Dashboard"
    echo "7. ⚙️  Settings"
    echo "8. ❌ Exit"
    echo ""
    read -p "Enter choice [1-8]: " choice
    
    case $choice in
        1) single_scan ;;
        2) monitor_scan ;;
        3) view_stats ;;
        4) network_analysis ;;
        5) export_data ;;
        6) web_dashboard ;;
        7) settings ;;
        8) exit 0 ;;
        *) echo "❌ Invalid option"; show_menu ;;
    esac
}

single_scan() {
    echo "🔍 Starting single WiFi scan..."
    python3 collector_kali.py
    echo ""
    read -p "Press Enter to continue..."
    show_menu
}

monitor_scan() {
    echo "🔄 Starting monitor mode scan..."
    echo "⚠️  This will put your wireless interface in monitor mode"
    read -p "Continue? (y/N): " confirm
    if [[ $confirm == [yY] ]]; then
        # Monitor mode scanning would go here
        echo "🚧 Monitor mode scanning - Coming soon!"
    fi
    echo ""
    read -p "Press Enter to continue..."
    show_menu
}

view_stats() {
    echo "📊 Viewing statistics..."
    python3 stats.py
    echo ""
    read -p "Press Enter to continue..."
    show_menu
}

network_analysis() {
    echo "🗺️ Running network analysis..."
    python3 network_analyzer.py
    echo ""
    read -p "Press Enter to continue..."
    show_menu
}

export_data() {
    echo "📤 Exporting data..."
    python3 multi_export.py
    echo ""
    read -p "Press Enter to continue..."
    show_menu
}

web_dashboard() {
    echo "🌐 Starting web dashboard..."
    echo "📱 Access at: http://localhost:8000"
    python3 dashboard.py
    echo ""
    read -p "Press Enter to continue..."
    show_menu
}

settings() {
    echo "⚙️ Settings"
    echo "1. 🔍 Show wireless interfaces"
    echo "2. 🗑️  Clear database"
    echo "3. 📁 Show data directory"
    echo "4. 🔙 Back to main menu"
    
    read -p "Enter choice: " setting_choice
    case $setting_choice in
        1) 
            echo "📡 Wireless interfaces:"
            iwconfig 2>/dev/null | grep "IEEE 802.11"
            ;;
        2) 
            read -p "⚠️ Clear all data? (y/N): " confirm
            if [[ $confirm == [yY] ]]; then
                rm -f data/wifi_networks.db
                echo "✅ Database cleared"
            fi
            ;;
        3) 
            echo "📁 Data directory: $(pwd)/data"
            ls -la data/ 2>/dev/null || echo "No data directory found"
            ;;
        4) ;;
    esac
    echo ""
    read -p "Press Enter to continue..."
    show_menu
}

check_root
show_menu
