import json
import os
from flask import Flask, render_template, jsonify, request

app = Flask(__name__)
ALERTS_FILE = 'snort_alerts.json'

def get_alerts():
    if not os.path.exists(ALERTS_FILE):
        return []
    try:
        with open(ALERTS_FILE, 'r') as f:
            data = json.load(f)
            # Sort newest first
            return sorted(data, key=lambda x: x['timestamp'], reverse=True)
    except Exception as e:
        print(f"Error reading alerts: {e}")
        return []

@app.route('/')
def dashboard():
    return render_template('index.html')

@app.route('/alerts')
def alerts_page():
    return render_template('alerts.html')

@app.route('/packet-capture')
def packet_capture():
    return render_template('packet_capture.html')

@app.route('/rules-mgt')
def rules_mgt():
    return render_template('rules_mgt.html')

@app.route('/settings')
def settings():
    return render_template('settings.html')

@app.route('/api/alerts')
def api_alerts():
    alerts = get_alerts()
    return jsonify({"status": "success", "data": alerts})

@app.route('/api/clear-data', methods=['POST'])
def clear_data():
    try:
        with open(ALERTS_FILE, 'w') as f:
            json.dump([], f)
        return jsonify({"status": "success", "message": "Alert data cleared."})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/stats')
def api_stats():
    alerts = get_alerts()
    total = len(alerts)
    high = len([a for a in alerts if a.get('severity') == 'High'])
    medium = len([a for a in alerts if a.get('severity') == 'Medium'])
    low = len([a for a in alerts if a.get('severity') == 'Low'])
    
    # Types of attacks for charts
    attack_types = {}
    for a in alerts:
        atype = a.get('alert_type', 'Unknown')
        attack_types[atype] = attack_types.get(atype, 0) + 1

    return jsonify({
        "status": "success",
        "stats": {
            "total_alerts": total,
            "high_severity": high,
            "medium_severity": medium,
            "low_severity": low,
            "attack_types": attack_types
        }
    })

if __name__ == '__main__':
    # Initialize the alerts file if not present
    if not os.path.exists(ALERTS_FILE):
        with open(ALERTS_FILE, 'w') as f:
            json.dump([], f)
    app.run(debug=True, host='0.0.0.0', port=5000)
