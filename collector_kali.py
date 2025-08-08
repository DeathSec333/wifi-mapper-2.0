#!/usr/bin/env python3
import subprocess
import sqlite3
import re
import os
from datetime import datetime

class KaliWiFiMapper:
    def __init__(self):
        self.db_path = "data/wifi_networks.db"
        self.interface = self.get_wireless_interface()
        self.init_database()
    
    def show_banner(self):
        print("╔══════════════════════════════════════════════════════════════╗")
        print("║                    💀 DeathSec WiFi Mapper 2.0 💀            ║")
        print("║                     Kali Linux Edition                       ║")
        print("║                        Created by DeathSec333               ║")
        print("╚══════════════════════════════════════════════════════════════╝")
        print()
    
    def get_wireless_interface(self):
        """Get wireless interface name"""
        try:
            result = subprocess.run(['iwconfig'], capture_output=True, text=True)
            for line in result.stdout.split('\n'):
                if 'IEEE 802.11' in line:
                    return line.split()[0]
        except:
            pass
        return 'wlan0'  # Default
    
    def init_database(self):
        os.makedirs("data", exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS networks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ssid TEXT,
                bssid TEXT UNIQUE,
                signal_strength INTEGER,
                encryption TEXT,
                channel INTEGER,
                frequency TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                security_level TEXT,
                latitude REAL,
                longitude REAL
            )
        ''')
        conn.commit()
        conn.close()
        print("✅ Database initialized")
    
    def scan_networks_kali(self):
        """Scan networks using iwlist on Kali Linux"""
        print(f"🔍 Scanning with interface: {self.interface}")
        
        try:
            # Enable interface
            subprocess.run(['sudo', 'ifconfig', self.interface, 'up'], 
                         capture_output=True)
            
            # Scan for networks
            result = subprocess.run(['sudo', 'iwlist', self.interface, 'scan'], 
                                  capture_output=True, text=True, timeout=30)
            
            if result.returncode != 0:
                print("❌ Scan failed. Try running with sudo or check interface.")
                return []
            
            return self.parse_iwlist_output(result.stdout)
            
        except subprocess.TimeoutExpired:
            print("⏰ Scan timeout - try again")
            return []
        except Exception as e:
            print(f"❌ Scan error: {e}")
            return []
    
    def parse_iwlist_output(self, output):
        """Parse iwlist scan output"""
        networks = []
        current_network = {}
        
        for line in output.split('\n'):
            line = line.strip()
            
            if 'Cell' in line and 'Address:' in line:
                if current_network:
                    networks.append(current_network)
                current_network = {}
                bssid_match = re.search(r'Address: ([0-9A-Fa-f:]{17})', line)
                if bssid_match:
                    current_network['bssid'] = bssid_match.group(1).lower()
            
            elif 'ESSID:' in line:
                essid_match = re.search(r'ESSID:"([^"]*)"', line)
                current_network['ssid'] = essid_match.group(1) if essid_match else ''
            
            elif 'Signal level=' in line:
                signal_match = re.search(r'Signal level=(-?\d+)', line)
                if signal_match:
                    current_network['signal_strength'] = int(signal_match.group(1))
            
            elif 'Encryption key:' in line:
                if 'on' in line:
                    current_network['encryption'] = 'WPA2'  # Default assumption
                else:
                    current_network['encryption'] = 'Open'
            
            elif 'Channel:' in line:
                channel_match = re.search(r'Channel:(\d+)', line)
                if channel_match:
                    current_network['channel'] = int(channel_match.group(1))
        
        if current_network:
            networks.append(current_network)
        
        return networks
    
    def save_network(self, network):
        """Save network to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        security_level = self.classify_security(network.get('signal_strength', -100))
        
        try:
            cursor.execute('''
                INSERT OR REPLACE INTO networks 
                (ssid, bssid, signal_strength, encryption, channel, security_level, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                network.get('ssid', ''),
                network.get('bssid', ''),
                network.get('signal_strength', -100),
                network.get('encryption', 'Unknown'),
                network.get('channel', 0),
                security_level,
                datetime.now()
            ))
            conn.commit()
        except sqlite3.Error as e:
            print(f"Database error: {e}")
        finally:
            conn.close()
    
    def classify_security(self, signal_strength):
        """Classify security level based on signal strength"""
        if signal_strength > -50:
            return "🔴 Very Strong"
        elif signal_strength > -70:
            return "🟡 Strong"
        elif signal_strength > -85:
            return "🔐 Good"
        else:
            return "🔵 Weak"
    
    def display_networks(self, networks):
        """Display found networks"""
        if not networks:
            print("❌ No networks found")
            return
        
        print(f"📡 Found {len(networks)} networks")
        print("-" * 80)
        
        for network in networks:
            ssid = network.get('ssid', 'Hidden')
            if not ssid:
                ssid = 'Hidden'
            
            signal = network.get('signal_strength', -100)
            bssid = network.get('bssid', 'Unknown')
            encryption = network.get('encryption', 'Unknown')
            channel = network.get('channel', 0)
            
            security_icon = self.classify_security(signal).split()[0]
            
            print(f"{security_icon} {ssid:<25} | {signal:>4}dBm | Ch:{channel:>2} | {bssid}")
        
        print("-" * 80)
    
    def run_scan(self):
        """Main scan function"""
        self.show_banner()
        print("🔍 Starting WiFi scan...")
        
        networks = self.scan_networks_kali()
        
        if networks:
            self.display_networks(networks)
            
            for network in networks:
                self.save_network(network)
            
            print(f"✅ Scan complete! {len(networks)} networks saved to database")
        else:
            print("❌ No networks found or scan failed")

if __name__ == "__main__":
    mapper = KaliWiFiMapper()
    mapper.run_scan()
