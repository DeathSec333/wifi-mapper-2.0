#!/usr/bin/env python3
import subprocess
import json
import sqlite3
import time
from datetime import datetime
import os

class DeathSecWiFiMapper:
    def __init__(self):
        self.db_path = "data/wifi_networks.db"
        self.ensure_directories()
        self.init_database()
        self.show_banner()
    
    def ensure_directories(self):
        os.makedirs("data", exist_ok=True)
        os.makedirs("logs", exist_ok=True)
        os.makedirs("exports", exist_ok=True)
    
    def show_banner(self):
        banner = """
╔══════════════════════════════════════════════════════════════╗
║                    💀 DeathSec WiFi Mapper 2.0 💀            ║
║                     Advanced Network Scanner                 ║
║                        Created by DeathSec333               ║
╚══════════════════════════════════════════════════════════════╝
        """
        print(banner)
    
    def init_database(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS networks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ssid TEXT,
                bssid TEXT UNIQUE,
                signal_strength INTEGER,
                encryption TEXT,
                frequency INTEGER,
                channel INTEGER,
                timestamp DATETIME,
                latitude REAL,
                longitude REAL,
                vendor TEXT,
                security_level TEXT
            )
        ''')
        conn.commit()
        conn.close()
        print("✅ Database initialized")
    
    def scan_networks_termux(self):
        """Scan using Termux API"""
        try:
            result = subprocess.run(['termux-wifi-scaninfo'], 
                                  capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                return json.loads(result.stdout)
            else:
                print("❌ Termux WiFi scan failed")
                return []
        except subprocess.TimeoutExpired:
            print("⏰ Scan timeout - trying alternative method")
            return []
        except Exception as e:
            print(f"❌ Error: {e}")
            return []
    
    def scan_networks_iwlist(self):
        """Alternative scan using iwlist"""
        try:
            result = subprocess.run(['iwlist', 'scan'], 
                                  capture_output=True, text=True)
            # Parse iwlist output (simplified)
            networks = []
            if result.returncode == 0:
                print("📡 Using iwlist scanner")
                # Basic parsing - you can enhance this
                lines = result.stdout.split('\n')
                current_network = {}
                for line in lines:
                    if 'ESSID:' in line:
                        ssid = line.split('ESSID:')[1].strip('"')
                        if ssid:
                            current_network['ssid'] = ssid
                    elif 'Address:' in line:
                        bssid = line.split('Address: ')[1].strip()
                        current_network['bssid'] = bssid
                    elif 'Signal level=' in line:
                        signal = line.split('Signal level=')[1].split(' ')[0]
                        current_network['rssi'] = int(signal) if signal.isdigit() else -50
                        networks.append(current_network.copy())
                        current_network = {}
            return networks
        except:
            return []
    
    def analyze_security(self, capabilities):
        """Analyze network security"""
        if not capabilities:
            return "OPEN", "🔓 High Risk"
        
        caps = capabilities.upper()
        if 'WPA3' in caps:
            return "WPA3", "🔒 Secure"
        elif 'WPA2' in caps:
            return "WPA2", "🔐 Good"
        elif 'WPA' in caps:
            return "WPA", "⚠️ Moderate"
        elif 'WEP' in caps:
            return "WEP", "🚨 Vulnerable"
        else:
            return "OPEN", "🔓 High Risk"
    
    def save_network(self, network_data):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        encryption, security_level = self.analyze_security(
            network_data.get('capabilities', '')
        )
        
        try:
            cursor.execute('''
                INSERT OR REPLACE INTO networks 
                (ssid, bssid, signal_strength, encryption, timestamp, security_level)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                network_data.get('ssid', 'Hidden Network'),
                network_data.get('bssid', ''),
                network_data.get('rssi', 0),
                encryption,
                datetime.now(),
                security_level
            ))
            conn.commit()
        except Exception as e:
            print(f"❌ Database error: {e}")
        finally:
            conn.close()
    
    def start_scan(self):
        print("🔍 Starting WiFi scan...")
        
        # Try Termux first, then iwlist
        networks = self.scan_networks_termux()
        if not networks:
            networks = self.scan_networks_iwlist()
        
        if not networks:
            print("❌ No networks found. Check permissions and try:")
            print("   pkg install termux-api")
            print("   termux-setup-storage")
            return
        
        print(f"📡 Found {len(networks)} networks")
        print("-" * 80)
        
        for network in networks:
            self.save_network(network)
            ssid = network.get('ssid', 'Hidden')
            signal = network.get('rssi', 0)
            bssid = network.get('bssid', 'Unknown')
            
            # Color coding based on signal strength
            if signal > -50:
                strength_icon = "🟢"
            elif signal > -70:
                strength_icon = "🟡"
            else:
                strength_icon = "🔴"
            
            print(f"{strength_icon} {ssid:<25} | {signal:>4}dBm | {bssid}")
        
        print("-" * 80)
        print(f"✅ Scan complete! {len(networks)} networks saved to database")

if __name__ == "__main__":
    mapper = DeathSecWiFiMapper()
    mapper.start_scan()
