import os
import time
import requests

# === CONFIG ===
BOT_TOKEN = "abcdefhg12345678910yadayadaydad"  # <- bot token
CHAT_ID = "12345678910"  # <- chat ID
DEVICES = {
    "192.168.1.1": "example name1",
    "192.168.1.2": "example name2",
    "192.168.1.3": "example name3",
    "192.168.1.4": "example name4",
}
PING_INTERVAL = 60  # seconds between checks

def send_telegram(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message
    }
    try:
        requests.post(url, data=payload)
    except Exception as e:
        print(f"Failed to send message: {e}")

def is_online(ip):
    if os.name == "nt":  # test for Windows
        response = os.system(f"ping -n 1 -w 1000 {ip} > nul")
    else:  # test for Linux
        response = os.system(f"ping -c 1 -W 1 {ip} > /dev/null 2>&1")
    return response == 0

if __name__ == "__main__":
    offline_devices = set()
    offline_since = {}
    while True:
        for ip, name in DEVICES.items():
            if is_online(ip):
                if ip in offline_devices:
                    send_telegram("✅ {} ({}) is back online.".format(ip, name))
                    offline_devices.remove(ip)
                    offline_since.pop(ip, None)
            else:
                if ip not in offline_devices:
                    send_telegram("⚠️ {} ({}) is DOWN!".format(ip, name))
                    offline_devices.add(ip)
                    offline_since[ip] = time.time()
                else:
                    down_time = time.time() - offline_since[ip]
                    if down_time > LONGOUTAGE:
                      send_telegram(f"⏰ {ip} ({name}) has been offline for over 30 minutes.")
                      offline_since[ip] = time.time() + 999999
        time.sleep(PING_INTERVAL)
