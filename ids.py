import time
import json
import os
import requests
from collections import defaultdict
from datetime import datetime, UTC
from scapy.all import sniff, IP, TCP

WEBHOOK_URL = "put webhook url"
PORT_THRESHOLD = 20
TIME_WINDOW = 10

port_hits = defaultdict(list)
last_alert = {}
threat_levels = defaultdict(int)
blocked_ips = set()

def load_blocked_ips():
    if os.path.exists("blocked_ips.json"):
        with open("blocked_ips.json", "r") as f:
            try:
                return set(json.load(f))
            except:
                return set()
    return set()

def save_blocked_ips():
    with open("blocked_ips.json", "w") as f:
        json.dump(list(blocked_ips), f, indent=4)

def save_log(target_ip, port_count):

    log_entry = {
        "ip": target_ip,
        "ports": port_count,
        "time": datetime.now(UTC).isoformat()
    }

    if os.path.exists("alerts.json"):
        with open("alerts.json", "r") as f:
            try:
                data = json.load(f)
            except:
                data = []
    else:
        data = []

    data.append(log_entry)

    with open("alerts.json", "w") as f:
        json.dump(data, f, indent=4)

def send_alert(target_ip, port_count):
    payload = {
        "content": None,
        "embeds": [{
            "title": "Port Scan Detected",
            "color": 16711680,
            "fields": [
                {"name": "Target", "value": target_ip, "inline": True},
                {"name": "Ports Hit", "value": str(port_count), "inline": True},
                {"name": "Time Window", "value": f"{TIME_WINDOW} seconds", "inline": True}
            ],
            "timestamp": datetime.now(UTC).isoformat()
        }]
    }

    try:
        requests.post(WEBHOOK_URL, json=payload, timeout=5)
        print(f"Alert sent for {target_ip}")
    except Exception as e:
        print(f"Failed to send alert: {e}")

def check_ports(packet):

    if IP in packet and TCP in packet and packet[IP].dst == "192.168.1.34":

        src_ip = packet[IP].src
        dst_port = packet[TCP].dport

        if src_ip in blocked_ips:
            return

        if packet[TCP].flags & 0x02:

            print(src_ip, "->", dst_port)

            current_time = time.time()

            port_hits[src_ip].append((current_time, dst_port))

            port_hits[src_ip] = [
                (t, p) for t, p in port_hits[src_ip]
                if current_time - t < TIME_WINDOW
            ]

            unique_ports = len(set(p for t, p in port_hits[src_ip]))

            if unique_ports >= PORT_THRESHOLD:

                if src_ip not in last_alert or current_time - last_alert[src_ip] > 60:

                    threat_levels[src_ip] += 1

                    print(f"Threat level for {src_ip}: {threat_levels[src_ip]}")

                    if threat_levels[src_ip] >= 2:
                        blocked_ips.add(src_ip)
                        save_blocked_ips()
                        print(f"{src_ip} added to blacklist")

                    save_log(src_ip, unique_ports)

                    send_alert(src_ip, unique_ports)

                    last_alert[src_ip] = current_time

                    port_hits[src_ip] = []

def main():

    global blocked_ips
    blocked_ips = load_blocked_ips()

    print(f"Starting IDS - watching for port scans ({PORT_THRESHOLD}+ ports in {TIME_WINDOW}s)")
    print("Press Ctrl+C to stop")

    sniff(filter="tcp", prn=check_ports, store=0)

if __name__ == "__main__":
    main()