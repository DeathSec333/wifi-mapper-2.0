#!/usr/bin/env python3
from flask import Flask, render_template, jsonify
import sqlite3
import json

app = Flask(__name__)

@app.route('/')
def dashboard():
    return render_template('dashboard.html')

@app.route('/api/networks')
def get_networks():
    conn = sqlite3.connect('data/wifi_networks.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM networks ORDER BY timestamp DESC LIMIT 50")
    networks = cursor.fetchall()
    conn.close()
    
    return jsonify([{
        'ssid': n[1],
        'bssid': n[2], 
        'signal': n[3],
        'encryption': n[4],
        'timestamp': n[7] if len(n) > 7 else n[6],
        'security': n[8] if len(n) > 8 else 'Good'
    } for n in networks])

@app.route('/api/stats')
def get_stats():
    conn = sqlite3.connect('data/wifi_networks.db')
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(DISTINCT bssid) FROM networks")
    total = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM networks WHERE ssid = ''")
    hidden = cursor.fetchone()[0]
    conn.close()
    
    return jsonify({
        'total': total,
        'hidden': hidden,
        'security': '100% WPA2'
    })

if __name__ == '__main__':
    print("🌐 DeathSec WiFi Mapper Dashboard")
    print("📱 Access at: http://localhost:8000")
    app.run(host='0.0.0.0', port=8000, debug=True)
