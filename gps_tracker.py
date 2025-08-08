#!/usr/bin/env python3
import subprocess
import json
import sqlite3
from datetime import datetime

class GPSTracker:
    def __init__(self):
        self.db_path = "data/wifi_networks.db"
        self.init_gps_table()
    
    def init_gps_table(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            ALTER TABLE networks ADD COLUMN latitude REAL DEFAULT NULL
        ''')
        cursor.execute('''
            ALTER TABLE networks ADD COLUMN longitude REAL DEFAULT NULL
        ''')
        conn.commit()
        conn.close()
    
    def get_location(self):
        try:
            result = subprocess.run(['termux-location'], 
                                  capture_output=True, text=True, timeout=15)
            if result.returncode == 0:
                location = json.loads(result.stdout)
                return location.get('latitude'), location.get('longitude')
        except Exception as e:
            print(f"❌ GPS Error: {e}")
        return None, None
    
    def update_network_locations(self):
        lat, lon = self.get_location()
        if lat and lon:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE networks 
                SET latitude = ?, longitude = ? 
                WHERE latitude IS NULL
            """, (lat, lon))
            updated = cursor.rowcount
            conn.commit()
            conn.close()
            print(f"📍 Updated {updated} networks with GPS: {lat:.6f}, {lon:.6f}")
        else:
            print("❌ Could not get GPS location. Enable location services.")

if __name__ == "__main__":
    tracker = GPSTracker()
    tracker.update_network_locations()
