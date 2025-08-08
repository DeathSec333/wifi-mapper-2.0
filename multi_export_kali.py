#!/usr/bin/env python3
import sqlite3
import csv
import json
import os
from datetime import datetime

class DataExporter:
    def __init__(self):
        self.db_path = "data/wifi_networks.db"
        self.export_dir = "exports"
    
    def get_all_networks(self):
        if not os.path.exists(self.db_path):
            return []
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT ssid, bssid, signal_strength, encryption, 
                   timestamp, security_level
            FROM networks 
            ORDER BY timestamp DESC
        """)
        results = cursor.fetchall()
        conn.close()
        return results
    
    def export_to_csv(self):
        networks = self.get_all_networks()
        if not networks:
            print("❌ No data to export")
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.export_dir}/wifi_networks_{timestamp}.csv"
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(['SSID', 'BSSID', 'Signal_Strength', 'Encryption', 'Timestamp', 'Security_Level'])
            writer.writerows(networks)
        
        print(f"✅ CSV exported to: {filename}")
        print(f"📊 Exported {len(networks)} networks")
    
    def export_to_json(self):
        networks = self.get_all_networks()
        if not networks:
            print("❌ No data to export")
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.export_dir}/wifi_networks_{timestamp}.json"
        
        # Convert to list of dictionaries
        network_list = []
        for network in networks:
            network_dict = {
                'ssid': network[0],
                'bssid': network[1],
                'signal_strength': network[2],
                'encryption': network[3],
                'timestamp': network[4],
                'security_level': network[5]
            }
            network_list.append(network_dict)
        
        # Create export data with metadata
        export_data = {
            'metadata': {
                'export_timestamp': datetime.now().isoformat(),
                'total_networks': len(network_list),
                'tool': 'DeathSec WiFi Mapper 2.0',
                'version': '2.0'
            },
            'networks': network_list
        }
        
        with open(filename, 'w', encoding='utf-8') as jsonfile:
            json.dump(export_data, jsonfile, indent=2, ensure_ascii=False)
        
        print(f"✅ JSON exported to: {filename}")
        print(f"📊 Exported {len(networks)} networks")
    
    def show_export_menu(self):
        print("📤 DeathSec WiFi Mapper - Data Export")
        print("=" * 40)
        print("1. Export to CSV")
        print("2. Export to JSON") 
        print("3. Export both formats")
        print("4. Exit")
        
        choice = input("\nEnter choice [1-4]: ")
        
        if choice == '1':
            self.export_to_csv()
        elif choice == '2':
            self.export_to_json()
        elif choice == '3':
            print("🔄 Exporting to both formats...")
            self.export_to_csv()
            self.export_to_json()
        elif choice == '4':
            return
        else:
            print("❌ Invalid choice")

if __name__ == "__main__":
    exporter = DataExporter()
    exporter.show_export_menu()
