import json
import time
import os
from datetime import datetime
from scapy.all import sniff, IP, TCP, UDP, ICMP, Raw

ALERTS_FILE = 'snort_alerts.json'

SYN_FLOOD_THRESHOLD = 50
PORT_SCAN_THRESHOLD = 20

# Memory arrays to track attack state (simplistic)
syn_counts = {}
port_scans = {}

def add_alert(alert_type, severity, description, src_ip, dst_ip, protocol):
    try:
        if not os.path.exists(ALERTS_FILE):
            alerts = []
        else:
            with open(ALERTS_FILE, 'r') as f:
                try:
                    alerts = json.load(f)
                except json.JSONDecodeError:
                    alerts = []
                    
        new_alert = {
            "id": f"SN-{int(time.time() * 1000)}",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "source_ip": src_ip,
            "dest_ip": dst_ip,
            "protocol": protocol,
            "alert_type": alert_type,
            "severity": severity,
            "description": description
        }
        
        alerts.append(new_alert)
        # Keep only the latest 100 alerts to prevent massive file sizes
        if len(alerts) > 100:
            alerts = alerts[-100:]
            
        with open(ALERTS_FILE, 'w') as f:
            json.dump(alerts, f, indent=4)
            
        print(f"[{new_alert['timestamp']}] REAL ALERT DETECTED: {alert_type} ({severity}) - {src_ip} -> {dst_ip}")
    except Exception as e:
        print(f"Error saving alert: {e}")

def get_protocol(pkt):
    if TCP in pkt: return "TCP"
    if UDP in pkt: return "UDP"
    if ICMP in pkt: return "ICMP"
    return "Other"

def analyze_packet(pkt):
    # Only analyze IP packets
    if not IP in pkt: return
    
    src_ip = pkt[IP].src
    dst_ip = pkt[IP].dst
    protocol = get_protocol(pkt)
    current_time = time.time()
    
    # RULE 1: Ping of Death (Oversized ICMP packets)
    if ICMP in pkt and len(pkt) > 1000:
        add_alert("Ping of Death", "Medium", f"Large ICMP packet detected ({len(pkt)} bytes)", src_ip, dst_ip, "ICMP")
        
    # Analyze TCP packets
    if TCP in pkt:
        src_port = pkt[TCP].sport
        dst_port = pkt[TCP].dport
        flags = pkt[TCP].flags
        
        # RULE 2: SYN Flood & Port Scans
        if flags & 0x02: # 'S' flags mapped to SYN
            # Track SYN counts per IP
            if src_ip not in syn_counts: syn_counts[src_ip] = []
            syn_counts[src_ip] = [t for t in syn_counts[src_ip] if current_time - t < 10]
            syn_counts[src_ip].append(current_time)
            
            if len(syn_counts[src_ip]) > SYN_FLOOD_THRESHOLD:
                add_alert("DDoS Attack", "High", "High volume SYN flood detected on network.", src_ip, dst_ip, "TCP")
                syn_counts[src_ip] = [] # Reset threshold to avoid console spam
            
            # Track scanned ports
            if src_ip not in port_scans: port_scans[src_ip] = set()
            port_scans[src_ip].add(dst_port)
            if len(port_scans[src_ip]) > PORT_SCAN_THRESHOLD:
                add_alert("Port Scan", "Medium", f"Sequential port sweeping detected ({len(port_scans[src_ip])} ports)", src_ip, dst_ip, "TCP")
                port_scans[src_ip].clear()
                
        # RULE 3: Basic Payload analysis (DPI signature matching)
        if pkt.haslayer(Raw):
            try:
                payload = pkt[Raw].load.decode('utf-8', errors='ignore').lower()
                
                # Check for SQL Injection keywords in raw HTTP payloads
                if "select" in payload and "from" in payload:
                    add_alert("SQL Injection", "High", "SQL keyword observed in clear text payload", src_ip, dst_ip, "TCP")
                
                # Check for XSS
                if "<script" in payload:
                    add_alert("XSS Attempt", "High", "Potential Cross-Site Scripting tag observed", src_ip, dst_ip, "TCP")
            except Exception:
                pass


def start_sniffer():
    print("--------------------------------------------------")
    print("STARTING REAL-TIME NIDS USING SCAPY")
    print("Listening to all network interfaces for malicious behavior...")
    print("Press Ctrl+C to exit.")
    print("--------------------------------------------------")
    
    if not os.path.exists(ALERTS_FILE):
        with open(ALERTS_FILE, 'w') as f:
            json.dump([], f)
            
    try:
        # Start sniffing with the defined callback function
        sniff(prn=analyze_packet, store=False)
    except PermissionError:
        print("\n[!] ERROR: Scapy requires Administrator privileges to capture raw packets.")
        print("Please run PowerShell or Command Prompt as Administrator, then restart this script.")
    except ImportError as e:
        print(f"\n[!] ERROR: Missing dependency. {e}")
        print("Please install pcap driver (like Npcap) if you are on Windows.")
    except Exception as e:
        print(f"\n[!] UNEXPECTED ERROR: {e}")

if __name__ == "__main__":
    start_sniffer()
