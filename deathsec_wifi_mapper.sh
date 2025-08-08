#!/bin/bash

# DeathSec WiFi Mapper 2.0 Launcher
clear

echo "🔥 DeathSec WiFi Mapper 2.0 🔥"
echo "================================"
echo ""

# Check and install dependencies
check_dependencies() {
    echo "🔧 Checking dependencies..."
    
    if ! command -v python &> /dev/null; then
        echo "📦 Installing Python..."
        pkg install python -y
    fi
    
    if ! command -v termux-wifi-scaninfo &> /dev/null; then
        echo "📦 Installing Termux API..."
        pkg install termux-api -y
        echo "⚠️  Please install Termux:API from F-Droid or Google Play"
    fi
    
    # Install Python requirements
    if [ -f "requirements.txt" ]; then
        echo "📦 Installing Python packages..."
        pip install -r requirements.txt --quiet
    fi
}

# Main menu
show_menu() {
    echo ""
    echo "🎯 Select an option:"
    echo "1. 🔍 Single WiFi Scan"
    echo "2. 🔄 Background Scanner"
    echo "3. 📊 View Statistics"
    echo "4. 🗺️  Generate Heatmap"
    echo "5. 📤 Export Data"
    echo "6. ⚙️  Settings"
    echo "7. ❌ Exit"
    echo ""
    read -p "Enter choice [1-7]: " choice
    
    case $choice in
        1) single_scan ;;
        2) background_scan ;;
        3) view_stats ;;
        4) generate_heatmap ;;
        5) export_data ;;
        6) settings ;;
        7) exit 0 ;;
        *) echo "❌ Invalid option"; show_menu ;;
    esac
}

single_scan() {
    echo "🔍 Starting single WiFi scan..."
    python collector.py
    echo ""
    read -p "Press Enter to continue..."
    show_menu
}

background_scan() {
    echo "🔄 Starting background scanner..."
    if [ -f "background_scanner.py" ]; then
        python background_scanner.py &
        echo "✅ Background scanner started (PID: $!)"
    else
        echo "❌ background_scanner.py not found"
    fi
    echo ""
    read -p "Press Enter to continue..."
    show_menu
}

view_stats() {
    echo "📊 Viewing statistics..."
    if [ -f "stats.py" ]; then
        python stats.py
    else
        echo "❌ stats.py not found"
    fi
    echo ""
    read -p "Press Enter to continue..."
    show_menu
}

generate_heatmap() {
    echo "🗺️ Generating heatmap..."
    echo "⚠️ Feature coming soon!"
    echo ""
    read -p "Press Enter to continue..."
    show_menu
}

export_data() {
    echo "📤 Exporting data..."
    if [ -f "multi_export.py" ]; then
        python multi_export.py
    else
        echo "❌ multi_export.py not found"
    fi
    echo ""
    read -p "Press Enter to continue..."
    show_menu
}

settings() {
    echo "⚙️ Settings"
    echo "1. 🗑️  Clear database"
    echo "2. 📁 Show data directory"
    echo "3. 🔙 Back to main menu"
    
    read -p "Enter choice: " setting_choice
    case $setting_choice in
        1) 
            read -p "⚠️ Clear all data? (y/N): " confirm
            if [[ $confirm == [yY] ]]; then
                rm -f data/wifi_networks.db
                echo "✅ Database cleared"
            fi
            ;;
        2) 
            echo "📁 Data directory: $(pwd)/data"
            ls -la data/ 2>/dev/null || echo "No data directory found"
            ;;
        3) ;;
    esac
    echo ""
    read -p "Press Enter to continue..."
    show_menu
}

# Main execution
check_dependencies
show_menu
