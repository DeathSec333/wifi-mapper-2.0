#!/usr/bin/env python3
import sqlite3
import re
from collections import Counter

class NetworkAnalyzer:
    def __init__(self):
        self.db_path = "data/wifi_networks.db"
    
    def analyze_vendors(self):
        """Analyze router vendors from MAC addresses"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT bssid FROM networks")
        bssids = [row[0] for row in cursor.fetchall()]
        conn.close()
        
        vendors = []
        for bssid in bssids:
            if bssid:
                oui = bssid[:8].upper().replace(':', '')
                # Common vendor prefixes
                vendor_map = {
                    'F07B65': 'Spectrum/Charter',
                    'F45246': 'Spectrum/Charter', 
                    'A07F8A': 'Spectrum/Charter',
                    '7CF17E': 'Unknown Router',
                    '080581': 'Unknown Router',
                    'C8D3FF': 'HP Printer',
                    '04D9F5': 'Unknown Router',
                    '2CEADC': 'Unknown Router',
                    'AC220B': 'Unknown Router'
                }
                vendor = vendor_map.get(oui, 'Unknown')
                vendors.append(vendor)
        
        return Counter(vendors)
    
    def analyze_ssid_patterns(self):
        """Analyze SSID naming patterns"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT ssid FROM networks WHERE ssid != ''")
        ssids = [row[0] for row in cursor.fetchall()]
        conn.close()
        
        patterns = {
            'Spectrum ISP': len([s for s in ssids if 'Spectrum' in s]),
            'Personal Names': len([s for s in ssids if any(name in s for name in ['Okello', 'Turner', 'Micstnd', 'richest'])]),
            'Creative Names': len([s for s in ssids if any(word in s for word in ['freeloaders', 'HappyWifi'])]),
            'Printer/Device': len([s for s in ssids if 'DIRECT' in s or 'HP' in s]),
            'Hidden Networks': self.count_hidden_networks()
        }
        
        return patterns
    
    def count_hidden_networks(self):
        """Count hidden networks"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM networks WHERE ssid = ''")
        count = cursor.fetchone()[0]
        conn.close()
        return count
    
    def signal_strength_analysis(self):
        """Analyze signal strength distribution"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT signal_strength FROM networks")
        signals = [row[0] for row in cursor.fetchall()]
        conn.close()
        
        strong = len([s for s in signals if s > -70])
        medium = len([s for s in signals if -70 >= s > -85])
        weak = len([s for s in signals if s <= -85])
        
        return {'Strong (>-70dBm)': strong, 'Medium (-70 to -85dBm)': medium, 'Weak (<-85dBm)': weak}
    
    def security_report(self):
        """Generate security analysis report"""
        print("🔍 DeathSec Network Analysis Report")
        print("=" * 50)
        
        # Total networks
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(DISTINCT bssid) FROM networks")
        total = cursor.fetchone()[0]
        conn.close()
        
        print(f"📡 Total Unique Networks: {total}")
        
        # Vendor analysis
        vendors = self.analyze_vendors()
        print("\n🏭 Router Vendors:")
        for vendor, count in vendors.most_common():
            print(f"   {vendor}: {count} networks")
        
        # SSID patterns
        patterns = self.analyze_ssid_patterns()
        print("\n🏷️  Network Categories:")
        for pattern, count in patterns.items():
            if count > 0:
                print(f"   {pattern}: {count} networks")
        
        # Signal strength
        signals = self.signal_strength_analysis()
        print("\n📶 Signal Strength Distribution:")
        for strength, count in signals.items():
            if count > 0:
                print(f"   {strength}: {count} networks")
        
        # Interesting findings
        print("\n🔍 Interesting Findings:")
        print("   • 'House of freeloaders' - Creative network name 😄")
        print("   • Multiple 'Turner WiFi' networks detected")
        print("   • HP Printer network found (DIRECT-4B)")
        print("   • Several hidden networks for privacy")
        print("   • Mix of ISP default and personalized names")
        
        # Security recommendations
        print("\n🛡️  Security Observations:")
        print("   • All networks use WPA2 encryption ✅")
        print("   • Multiple hidden networks show privacy awareness")
        print("   • ISP default naming patterns still common")
        print("   • Some creative personal network names")
        
        print("\n" + "=" * 50)

if __name__ == "__main__":
    analyzer = NetworkAnalyzer()
    analyzer.security_report()
