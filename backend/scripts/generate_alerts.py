import requests
import random
import time

URL = "http://127.0.0.1:8000/alerts"

types = ["login", "malware", "data_exfil", "phishing"]
severity = ["low", "medium", "high", "critical"]

for i in range(200):
    payload = {
        "alert_type": random.choice(types),
        "severity": random.choice(severity),
        "source_ip": f"192.168.1.{random.randint(1,254)}",
        "description": "Simulated alert load test"
    }

    r = requests.post(URL, json=payload)
    print(i, r.status_code)

    time.sleep(0.05)
