# 🛡️ Snort — Network Intrusion Detection & Protection System

A web-based dashboard for monitoring, detecting, and visualizing network intrusions in real time. Built around **Snort**-style detection logic, it ships with three interchangeable detection engines — a synthetic simulator, a pure-Python live sniffer (Scapy), and a real Snort-engine bridge — all feeding into one Flask + Chart.js dashboard.

The system analyzes traffic based on IP addresses, ports, and protocols, matches it against detection rules, and raises severity-tagged alerts for threats like SQL injection, XSS, DDoS/SYN floods, port scans, malware beacons, and brute-force attempts.

---

## ✨ Features

- **Live Dashboard** — dark-mode, glassmorphic UI that polls for new alerts every 2 seconds without a full page reload, so counters and charts update smoothly.
- **Three Detection Modes** (use any one, or swap between them):
  1. **Simulator** (`snort_simulator.py`) — generates realistic synthetic alerts on a timer. No admin rights or packet capture drivers needed; great for demos and UI development.
  2. **Real-Time Sniffer** (`real_nids.py`) — uses Scapy to sniff live traffic and applies custom detection rules (SYN flood, port scan, oversized ICMP, plaintext SQLi/XSS signatures) directly in Python.
  3. **Real Snort Bridge** (`run_real_snort.py` / `snort_log_parser.py`) — pipes actual Snort engine output (console stream or `alert.ids`/`alert_fast` log file) into the same dashboard, so you can go from simulation to a genuine Snort install without changing the UI.
- **Attack Traffic Generator** (`attack_generator.py`) — fires real DDoS, port scan, SQL injection, and XSS traffic at your own machine so you can watch `real_nids.py` catch it live.
- **Severity Classification** — every alert is tagged Low / Medium / High with a description and unique ID.
- **Analytics Charts** — Chart.js visualizations breaking down alert volume by attack type and severity.
- **Rules Management, Packet Capture & Settings pages** — additional dashboard views for managing rules and inspecting capture activity.
- **REST API** — `/api/alerts` and `/api/stats` endpoints serve JSON for the frontend (or any other client).

---

## 🏗️ Architecture

```
 Detection Engine                 Storage                 Dashboard
┌────────────────────┐      ┌──────────────────┐      ┌───────────────────┐
│ snort_simulator.py  │      │                  │      │                    │
│ real_nids.py        │─────▶│ snort_alerts.json │◀────▶│ app.py (Flask)     │
│ run_real_snort.py + │      │                  │      │  + templates/*.html│
│ snort_log_parser.py │      └──────────────────┘      │  + static/*.js/css │
└────────────────────┘                                 └───────────────────┘
```

Every detection engine writes to the same `snort_alerts.json` file (capped at the most recent 100–500 alerts). The Flask app just reads that file and serves it to the browser — so any engine can be swapped in without touching the frontend.

---

## 📁 Project Structure

```
Snort/
├── app.py                 # Flask server: routes + /api/alerts, /api/stats
├── snort_simulator.py      # Synthetic alert generator (no admin rights needed)
├── real_nids.py             # Live Scapy-based sniffer with custom detection rules
├── attack_generator.py     # Fires DDoS/port-scan/SQLi/XSS traffic at localhost for testing
├── run_real_snort.py        # Launches real Snort.exe and streams its console output into the dashboard
├── snort_log_parser.py      # Tails a real Snort log file (alert.ids / alert_fast) into the dashboard
├── snort_alerts.json         # Shared alert store (auto-created, auto-trimmed)
├── requirements.txt         # Flask, scapy
├── start_system.bat         # One-click launcher (dashboard + real Snort bridge) for Windows
├── static/
│   ├── chart.js
│   ├── script.js
│   └── style.css
└── templates/
    ├── index.html            # Main dashboard
    ├── alerts.html           # Alert list/history view
    ├── packet_capture.html   # Packet capture view
    ├── rules_mgt.html        # Rules management view
    └── settings.html         # Settings view
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.9+
- pip

### 1. Install dependencies
```bash
cd Snort
pip install -r requirements.txt
```

### 2. Choose a detection mode

**Option A — Simulator (easiest, no admin rights required)**
```bash
python snort_simulator.py
```
This continuously writes synthetic alerts into `snort_alerts.json`.

**Option B — Live sniffer (real packets, custom Python rules)**
```bash
python real_nids.py
```
> Requires elevated/administrator privileges to capture raw packets, plus Npcap (Windows) or libpcap (Linux/macOS) installed. In another terminal, run `python attack_generator.py` to generate real attack traffic against your machine and watch it get caught live.

**Option C — Real Snort engine bridge**
```bash
python run_real_snort.py
```
> Requires an actual Snort installation (`C:\Snort\bin\snort.exe` by default on Windows — edit the path constants at the top of the script for your setup). Alternatively, use `snort_log_parser.py` to tail an existing Snort log file (`alert.ids` / `alert_fast`) instead of capturing console output directly.

### 3. Start the dashboard
```bash
python app.py
```
Open **http://127.0.0.1:5000** in your browser.

### Windows one-click launch
`start_system.bat` starts the dashboard and the real Snort bridge together in separate windows.

---

## 🔌 API Reference

| Endpoint | Method | Description |
|---|---|---|
| `/api/alerts` | GET | Returns all stored alerts, newest first |
| `/api/stats` | GET | Returns totals by severity and a breakdown by attack type (for charts) |
| `/api/clear-data` | POST | Clears all stored alerts |

**Alert object shape:**
```json
{
  "id": "SN-1719580000000",
  "timestamp": "2026-07-12 14:30:00",
  "source_ip": "192.168.1.10",
  "dest_ip": "192.168.1.50",
  "protocol": "TCP",
  "alert_type": "SQL Injection",
  "severity": "High",
  "description": "Attempted SQL injection on web port."
}
```

---

## 🧩 Tech Stack

- **Backend:** Python, Flask
- **Detection:** Scapy (packet capture/analysis), Snort (real engine integration)
- **Frontend:** HTML, CSS, vanilla JS, Chart.js
- **Storage:** Flat-file JSON (no database required)

---

## ⚠️ Notes & Limitations

- `real_nids.py` requires administrator/root privileges and a packet capture driver (Npcap/libpcap) — it will print a clear error if these are missing.
- `run_real_snort.py` and `snort_log_parser.py` currently hardcode Windows-style paths (`C:\Snort\...`); update these constants for Linux/macOS Snort installs.
- The dashboard reads and rewrites the same JSON file for every alert, which is fine for demo/coursework-scale traffic but isn't meant to scale to production packet volumes — swap in a real database for that.

## 📄 License

MIT — see [LICENSE](./LICENSE).
