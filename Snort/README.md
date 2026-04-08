# NIDS - Network Intrusion Detection System Dashboard

This project is a web-based dashboard for Network Intrusion Detection Systems (NIDS) like Snort.
Built using Python (Flask), HTML, CSS, and JS (Chart.js) for a premium dynamic UI with animated alerts.

## Features Included
1. **Packet Capture & Alert Generation Simulation:** Since native Snort integration requires OS-level libpcap configuration which may not be present, a robust Snort simulator (`snort_simulator.py`) is included. It generates synthetic attack patterns (SQLi, DDoS, XSS, etc.).
2. **Attack Detection Categories:** Categorization into Low, Medium, and High severity alerts with detailed descriptions and unique IDs.
3. **Web Dashboard:** A premium, dark-mode, glassmorphic UI built with pure CSS and HTML. It fetches new alerts every 2 seconds without full page reloads to maintain states and animations.
4. **Interactive Analytics:** Uses Chart.js to draw beautiful charts depicting the distribution of various attack prototypes (SQLi vs DDoS vs Port Scans).

## Setup & Running

1. **Install Python Requirements:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Start the Simulator:**
   Open a terminal and run the simulator to start injecting packet detection logs:
   ```bash
   python snort_simulator.py
   ```
   *Note: This creates and continuously updates `snort_alerts.json`.*

3. **Start the Web Dashboard:**
   Open another terminal and start the Flask server:
   ```bash
   python app.py
   ```
   Then open `http://127.0.0.1:5000` in your web browser.
