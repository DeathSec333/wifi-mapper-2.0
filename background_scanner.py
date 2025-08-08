#!/usr/bin/env python3
import time
from collector import DeathSecWiFiMapper

class BackgroundScanner:
    def __init__(self, interval=60):
        self.interval = interval
        self.mapper = DeathSecWiFiMapper()
        self.running = True
    
    def start_background_scan(self):
        print(f"🔄 Starting background scanner (interval: {self.interval}s)")
        print("Press Ctrl+C to stop")
        
        scan_count = 0
        try:
            while self.running:
                scan_count += 1
                print(f"\n📡 Background Scan #{scan_count}")
                
                networks = self.mapper.scan_networks_termux()
                
                if networks:
                    for network in networks:
                        self.mapper.save_network(network)
                    print(f"✅ Found and saved {len(networks)} networks")
                else:
                    print("❌ No networks found in this scan")
                
                print(f"⏰ Waiting {self.interval} seconds for next scan...")
                time.sleep(self.interval)
                
        except KeyboardInterrupt:
            print("\n🛑 Background scanner stopped by user")

if __name__ == "__main__":
    scanner = BackgroundScanner(interval=30)
    scanner.start_background_scan()
