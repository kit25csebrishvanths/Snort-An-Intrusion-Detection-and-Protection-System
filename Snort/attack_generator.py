import socket
import time
import requests
import random
import threading
import sys

# Windows Scapy often ignores 127.0.0.1 traffic, so we target the LAN IP
def get_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return '127.0.0.1'

TARGET_IP = get_ip()

def generate_dos():
    print(f"Generating DDoS (SYN Flood) traffic to {TARGET_IP}...")
    try:
        # Simple loop creating many short-lived socket connections
        for _ in range(60):
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(0.1)
            try:
                s.connect((TARGET_IP, 5000))
            except:
                pass
            finally:
                s.close()
    except Exception as e:
        print("DOS Error:", e)

def generate_port_scan():
    print(f"Generating Port Scan traffic to {TARGET_IP}...")
    ports = random.sample(range(1000, 9000), 25)
    for p in ports:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.05)
        try:
            s.connect((TARGET_IP, p))
        except:
            pass
        finally:
            s.close()

def generate_sql_injection():
    print(f"Generating SQL Injection payload to {TARGET_IP} in clear-text HTTP...")
    try:
        payload = "SELECT * FROM users WHERE username = 'admin' --"
        requests.get(f"http://{TARGET_IP}:5000/?query={payload}", timeout=1)
    except:
        pass

def generate_xss():
    print(f"Generating XSS Payload to {TARGET_IP} in clear-text HTTP...")
    try:
        payload = "<script>alert('hacked')</script>"
        requests.get(f"http://{TARGET_IP}:5000/?query={payload}", timeout=1)
    except:
        pass

if __name__ == '__main__':
    print("---------------------------------------------------------")
    print(f"Starting Attack Generator against {TARGET_IP} ")
    print("This will trigger your LIVE NIDS engine (real_nids.py).")
    print("---------------------------------------------------------")
    while True:
        attacks = [generate_dos, generate_port_scan, generate_sql_injection, generate_xss]
        attack = random.choice(attacks)
        attack()
        time.sleep(3)
