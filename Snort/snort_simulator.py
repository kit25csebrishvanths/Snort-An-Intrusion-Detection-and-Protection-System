import json
import time
import random
import os
from datetime import datetime

ALERTS_FILE = 'snort_alerts.json'

ATTACK_TYPES = [
    {"type": "SQL Injection", "severity": "High", "desc": "Attempted SQL injection on web port."},
    {"type": "DDoS Attack", "severity": "High", "desc": "High volume SYN flood detected."},
    {"type": "Port Scan", "severity": "Medium", "desc": "Sequential port sweeping detected."},
    {"type": "XSS Attempt", "severity": "Medium", "desc": "Cross Site Scripting payload detected."},
    {"type": "Malware Beacon", "severity": "High", "desc": "Suspicious outbound connection to known C2 server."},
    {"type": "Ping Sweep", "severity": "Low", "desc": "ICMP echo requests to multiple hosts."},
    {"type": "SSH Brute Force", "severity": "High", "desc": "Multiple failed SSH login attempts."}
]

PROTOCOLS = ["TCP", "UDP", "ICMP"]

def generate_ip():
    return f"{random.randint(10, 255)}.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 254)}"

def main():
    print("Starting Snort NIDS Simulator...")
    print("This simulator will inject continuous attack detections into the alerts file.")
    
    if not os.path.exists(ALERTS_FILE):
        with open(ALERTS_FILE, 'w') as f:
            json.dump([], f)
            
    try:
        while True:
            # Read existing
            with open(ALERTS_FILE, 'r') as f:
                try:
                    alerts = json.load(f)
                except:
                    alerts = []
            
            # Generate new alert
            attack = random.choice(ATTACK_TYPES)
            new_alert = {
                "id": f"SN-{int(time.time() * 1000)}",
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "source_ip": generate_ip(),
                "dest_ip": f"192.168.1.{random.randint(10, 50)}",
                "protocol": random.choice(PROTOCOLS),
                "alert_type": attack["type"],
                "severity": attack["severity"],
                "description": attack["desc"]
            }
            
            alerts.append(new_alert)
            # keep only the last 100 to avoid huge files
            if len(alerts) > 100:
                alerts = alerts[-100:]
                
            with open(ALERTS_FILE, 'w') as f:
                json.dump(alerts, f, indent=4)
                
            print(f"[{new_alert['timestamp']}] ALERT GENERATED: {new_alert['alert_type']} ({new_alert['severity']}) - {new_alert['source_ip']} -> {new_alert['dest_ip']}")
            
            # Wait a bit before the next packet/attack
            time.sleep(random.uniform(2.0, 5.0))
            
    except KeyboardInterrupt:
        print("\nSimulator stopped.")

if __name__ == '__main__':
    main()
