#!/usr/bin/env python3
import sqlite3
import os
from datetime import datetime

class WiFiStats:
    def __init__(self):
        self.db_path = "data/wifi_networks.db"
        
    def show_banner(self):
        print("📊 DeathSec WiFi Mapper - Statistics Dashboard")
        print("=" * 50)
    
    def get_total_networks(self):
        if not os.path.exists(self.db_path):
            return 0
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(DISTINCT bssid) FROM networks")
        count = cursor.fetchone()[0]
        conn.close()
        return count
    
    def get_security_breakdown(self):
        if not os.path.exists(self.db_path):
            return {}
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT encryption, COUNT(*) FROM networks GROUP BY encryption")
        results = cursor.fetchall()
        conn.close()
        return dict(results)
    
    def show_stats(self):
        self.show_banner()
        
        total = self.get_total_networks()
        print(f"🌐 Total Networks Discovered: {total}")
        
        if total == 0:
            print("❌ No data found. Run a scan first!")
            return
        
        # Security breakdown
        security = self.get_security_breakdown()
        print("\n🔒 Security Analysis:")
        for enc_type, count in security.items():
            percentage = (count / total) * 100
            print(f"   {enc_type}: {count} networks ({percentage:.1f}%)")
        
        print("\n" + "=" * 50)

if __name__ == "__main__":
    stats = WiFiStats()
    stats.show_stats()
