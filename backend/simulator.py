"""
Standalone IoT Data Simulator — simulator.py

Run this script separately when the Flask server (app.py) is already running.
It continuously generates random IoT sensor payloads and POSTs them to
/receive-data every 3 seconds.
"""

import random
import time
from datetime import datetime

import requests

# ─────────────────────────────────────────────────────────────────────────────
# Configuration
# ─────────────────────────────────────────────────────────────────────────────

SERVER_URL         = "http://127.0.0.1:5000/receive-data"
SIMULATOR_INTERVAL = 3   # seconds between each simulated reading

# ─────────────────────────────────────────────────────────────────────────────
# Simulator Loop
# ─────────────────────────────────────────────────────────────────────────────

print("[Simulator] Standalone IoT data simulator started.")
print(f"[Simulator] Sending data to {SERVER_URL} every {SIMULATOR_INTERVAL}s\n")

while True:
    payload = {
        "device_id": f"sensor_{random.randint(1, 5)}",
        "data_size": round(random.uniform(100, 1000), 2),
        "timestamp": datetime.now().isoformat()
    }

    try:
        response = requests.post(SERVER_URL, json=payload, timeout=5)
        print(f"[Simulator] Sent     → device={payload['device_id']}  "
              f"size={payload['data_size']} KB  ts={payload['timestamp']}")
        print(f"[Simulator] Response ← {response.json()}\n")
    except Exception as exc:
        print(f"[Simulator] Error: {exc}\n")

    time.sleep(SIMULATOR_INTERVAL)