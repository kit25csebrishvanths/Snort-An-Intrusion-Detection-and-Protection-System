import subprocess
import time
import json
import os
import sys
from datetime import datetime

# Windows paths for Snort
SNORT_EXEC = r"C:\Snort\bin\snort.exe"
SNORT_CONF = r"C:\Snort\etc\snort.conf"
UI_ALERTS_FILE = 'snort_alerts.json'

# Snort is installed on interface 5 from our previous check
NETWORK_INTERFACE = "5"

def parse_console_line(line):
    # Example FAST/Console log line: 
    # 06/02-13:21:50.082725  [**] [1:1000001:0] SQL Injection Detected [**] [Priority: 2] {TCP} 192.168.1.5:42131 -> 192.168.1.10:80
    try:
        if "[**]" not in line:
            return None
        parts = line.split("[**]")
        
        # Parse timestamp and message body
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        rule_info = parts[1].strip()
        rule_desc = rule_info.split("] ", 1)[-1] 
        
        net_info = parts[2].strip()
        
        priority_str = "Medium"
        if "[Priority: 1]" in net_info: priority_str = "High"
        elif "[Priority: 3]" in net_info: priority_str = "Low"
        
        protocol = "Unknown"
        if "TCP" in net_info.upper(): protocol = "TCP"
        elif "UDP" in net_info.upper(): protocol = "UDP"
        elif "ICMP" in net_info.upper(): protocol = "ICMP"
        
        # Safely extract IP string after the protocol brackets
        ip_string = net_info.split("}")[-1].strip() if "}" in net_info else net_info.split("]")[-1].strip()
        ips = ip_string.split(" -> ")
        
        def extract_ip(full_ip_str):
            if not full_ip_str: return "Unknown"
            # If IPv4 (contains dot), trim port by safely splitting on colon from the right
            if "." in full_ip_str and ":" in full_ip_str:
                return full_ip_str.rsplit(":", 1)[0]
            # For IPv6, Snort usually just writes the raw IPv6 address without a port for ICMP
            return full_ip_str

        src_ip = extract_ip(ips[0]) if len(ips) > 0 else "Unknown"
        dst_ip = extract_ip(ips[1]) if len(ips) > 1 else "Unknown"
        
        return {
            "id": f"SN-{int(time.time() * 1000)}",
            "timestamp": timestamp,
            "source_ip": src_ip,
            "dest_ip": dst_ip,
            "protocol": protocol,
            "alert_type": rule_desc[:30],
            "severity": priority_str,
            "description": f"Snort hardware engine detected {rule_desc}"
        }
    except Exception as e:
        return None

def start_snort_bridge():
    print("==================================================")
    print("STARTING REAL SNORT ENGINE BRIDGE")
    print(f"Executing: {SNORT_EXEC} on interface {NETWORK_INTERFACE}")
    print("Routing detected alerts into web dashboard...")
    print("==================================================\n")

    if not os.path.exists(SNORT_EXEC):
        print(f"ERROR: Cannot find {SNORT_EXEC}.")
        print("Please ensure Snort is installed correctly in C:\\Snort")
        sys.exit(1)

    cmd = [
        SNORT_EXEC, 
        "-i", NETWORK_INTERFACE, 
        "-c", SNORT_CONF, 
        "-A", "console", 
        "-l", "C:\\Snort\\log",
        "-q" # Quiet mode, only print alerts
    ]

    try:
        # Launch snort engine and intercept its console output directly!
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        
        for line in iter(process.stdout.readline, ''):
            if "Initializing" in line or line.strip() == "":
                continue

            parsed_alert = parse_console_line(line)
            if parsed_alert:
                print(f"[LIVE DETECT] {parsed_alert['alert_type']} ({parsed_alert['severity']}) -> {parsed_alert['source_ip']} to {parsed_alert['dest_ip']}")
                
                alerts = []
                if os.path.exists(UI_ALERTS_FILE):
                    try:
                        with open(UI_ALERTS_FILE, 'r') as f:
                            alerts = json.load(f)
                    except json.JSONDecodeError:
                        pass
                        
                alerts.append(parsed_alert)
                if len(alerts) > 500:
                    alerts = alerts[-500:]
                    
                with open(UI_ALERTS_FILE, 'w') as f:
                    json.dump(alerts, f, indent=4)
            else:
                # Print other errors/infos for debugging if it isn't an alert pattern
                if "ERROR" in line or "WARNING" in line:
                    print(line.strip())

    except KeyboardInterrupt:
        print("\nStopping Snort engine bridge...")
        process.terminate()
    except Exception as e:
        print(f"Error bridging snort: {str(e)}")

if __name__ == "__main__":
    start_snort_bridge()
