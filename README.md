> **Hello! I am Akshay. I am using Copilot to generate this README because writing readmes manually is lame.** 🤖

---

# 🛡️ Mini-IDS - Intrusion Detection System

A lightweight Python-based **Intrusion Detection System (IDS)** that monitors network traffic for port scan attacks in real-time and sends alerts via Discord webhooks.

## ✨ Features

- **Real-time Port Scan Detection** - Monitors incoming TCP connections and identifies scanning patterns
- **Configurable Threat Threshold** - Detects when 20+ unique ports are hit within a 10-second window
- **IP Blacklisting** - Automatically blocks repeat offenders after 2 threat detections
- **Discord Alerts** - Sends webhook notifications with attack details
- **JSON Logging** - Persistent storage of all detected threats in `alerts.json`
- **Persistent Blocked IPs** - Maintains a blacklist in `blocked_ips.json` across sessions

## 📋 Requirements

- Python 3.8+
- `scapy` - For packet sniffing
- `requests` - For Discord webhook integration
- Root/Administrator privileges (for packet capture)

## ⚙️ Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/akshaytheflash/mini-ids.git
   cd mini-ids
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Discord Webhook** (see Configuration section below)

4. **Run with elevated privileges**
   ```bash
   sudo python ids.py
   ```

## 🔧 Configuration

Edit the constants at the top of `ids.py`:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `WEBHOOK_URL` | `"put webhook url"` | Discord webhook URL for alerts |
| `PORT_THRESHOLD` | `20` | Number of unique ports to trigger alert |
| `TIME_WINDOW` | `10` | Time window in seconds for port scan detection |
| Target IP (line 76) | `"192.168.1.34"` | The machine to monitor |

### Setting up Discord Webhook

1. Go to your Discord server → Server Settings → Webhooks
2. Click "Create Webhook"
3. Name it "IDS Alert" and copy the URL
4. Paste the URL in the `WEBHOOK_URL` variable

## 🔍 How It Works

1. **Packet Sniffing** - Uses Scapy to capture TCP packets destined for the target IP
2. **Port Tracking** - Records each unique port hit within the time window
3. **Threat Detection** - When 20+ unique ports are hit in 10 seconds, it's flagged as a scan
4. **Escalation** - Same IP attacking twice gets blacklisted permanently
5. **Notifications** - Discord webhook sends formatted embeds with attack details
6. **Logging** - All alerts stored in JSON for analysis

## 📊 Output Files

### `alerts.json`
Records every detected port scan:
```json
[
  {
    "ip": "192.168.1.50",
    "ports": 25,
    "time": "2026-05-18T14:30:45.123456+00:00"
  }
]
```

### `blocked_ips.json`
Maintains list of permanently blocked IPs:
```json
["192.168.1.50", "192.168.1.100"]
```

## 📢 Alert Example

When a port scan is detected, you'll receive a Discord message like:

```
🚨 Port Scan Detected
├─ Target: 192.168.1.34
├─ Ports Hit: 25
└─ Time Window: 10 seconds
```

## 🚀 Usage

```bash
# Run as root (required for packet capture)
sudo python ids.py

# Output:
# Starting IDS - watching for port scans (20+ ports in 10s)
# Press Ctrl+C to stop
# 192.168.1.50 -> 80
# 192.168.1.50 -> 443
# ... (more ports)
# Threat level for 192.168.1.50: 1
# Alert sent for 192.168.1.50
```

## 🛑 Limitations

- Only monitors **TCP SYN scans** (packets with SYN flag set)
- Requires **root/administrator privileges**
- Must be run on the **same network segment** as the target
- Hardcoded target IP (192.168.1.34) - modify for different targets
- No UDP scan detection
- No logging of blocked attempts

## 🚨 Important Notes

- **Legal Disclaimer**: Use only for monitoring networks you own or have permission to monitor
- **Root Access**: Packet sniffing requires elevated privileges
- **Network Performance**: May have minimal impact on high-traffic networks
- **False Positives**: Aggressive port scanners or vulnerability assessments may trigger alerts

## 🔮 Future Enhancements

- [ ] Web UI dashboard for viewing alerts
- [ ] Multi-target IP monitoring
- [ ] UDP scan detection
- [ ] Configurable alert thresholds via config file
- [ ] Email notification support
- [ ] Machine learning for pattern recognition
- [ ] Integration with Slack/Teams

## 📝 License

No license specified. Use at your own discretion.

---

**Made with ❤️ by Akshay using GitHub Copilot**
