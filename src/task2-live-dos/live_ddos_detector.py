import os
import time
from datetime import datetime
from scapy.all import sniff, IP

# লাইভ ডেটা রাখার জন্য গ্লোবাল ভেরিয়েবল
ip_request_count = {}
ip_last_seen = {}
malicious_ips = set()

TARGET_IP = "192.168.1.2"
TIME_INTERVAL = 1.5
MAX_REQUESTS = 20

def log_attack(ip):
    log_file = "blocked_ips.log"
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{current_time}] LIVE ALERT: DDoS Attack Detected! Source: {ip} -> Action: BLOCKED\n"
    
    with open(log_file, "a") as f:
        f.write(log_entry)
    print(f"[*] LOGGED: Threat event successfully saved to '{log_file}'")

def block_ip(ip):
    print(f"\n[!] Executing Firewall Rule: Blocking IP {ip}...")
    os.system(f"iptables -A INPUT -s {ip} -j DROP")
    print(f"[*] SUCCESS: {ip} has been successfully blocked by iptables!")
    log_attack(ip)

# প্রতিটি নতুন প্যাকেট আসার সাথে সাথে এই ফাংশনটি কল হবে
def process_packet(packet):
    if IP in packet:
        src_ip = packet[IP].src
        
        # আমাদের নিজেদের (Kali) আইপি ইগনোর করা
        if src_ip == TARGET_IP:
            return

        current_time = time.time()

        if src_ip in ip_last_seen:
            time_diff = current_time - ip_last_seen[src_ip]

            if time_diff < TIME_INTERVAL:
                ip_request_count[src_ip] += 1
            else:
                ip_request_count[src_ip] = 1
        else:
            ip_request_count[src_ip] = 1

        ip_last_seen[src_ip] = current_time

        # যদি রিকোয়েস্ট লিমিট ক্রস করে এবং আগে ব্লক না হয়ে থাকে
        if ip_request_count[src_ip] > MAX_REQUESTS:
            if src_ip not in malicious_ips:
                malicious_ips.add(src_ip)
                print(f"\n[!] WARNING! LIVE DDoS behavior detected from IP: {src_ip}")
                block_ip(src_ip)

if __name__ == "__main__":
    print("[*] Starting LIVE Dynamic Network Monitoring on 'eth0'...")
    print("[*] Waiting for traffic... (Press Ctrl+C to stop)")
    
    # sniff() ফাংশনটি ইনফিনিট লুপে eth0 থেকে লাইভ ট্রাফিক মনিটর করবে
    sniff(iface="eth0", prn=process_packet, store=0)
