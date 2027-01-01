import os
import time
import socket
from datetime import datetime
from scapy.all import sniff, IP, ICMP
from collections import defaultdict


def get_own_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:

        s.connect(('10.255.255.255', 1))
        ip = s.getsockname()[0]
    except Exception:
        ip = '127.0.0.1'
    finally:
        s.close()
    return ip

TARGET_IP = get_own_ip()
TIME_WINDOW = 10.0        
GLOBAL_LIMIT = 15        
PER_IP_LIMIT = 4        

window_start = time.time()
total_pings = 0
ip_ping_counts = defaultdict(int)
blocked_ips = set()

def log_every_ping(ip):
    with open("ping_traffic.log", "a") as f:
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        f.write(f"[{current_time}] Ping Request Received From: {ip}\n")

def block_malicious_ip(ip):
    if ip not in blocked_ips:
        print(f"[!] ACTION: Blocking Malicious IP -> {ip}")
        os.system(f"iptables -A INPUT -s {ip} -j DROP")
        blocked_ips.add(ip)
        
        with open("firewall_blocks.log", "a") as f:
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"[{current_time}] BLOCKED DISTRIBUTED ATTACKER: {ip}\n")

def process_packet(packet):
    global window_start, total_pings, ip_ping_counts
    
    if IP in packet and ICMP in packet and packet[ICMP].type == 8:
        src_ip = packet[IP].src
        
        if src_ip == TARGET_IP: return
        
        log_every_ping(src_ip)
        current_time = time.time()
        
        if current_time - window_start > TIME_WINDOW:
            window_start = current_time
            total_pings = 0
            ip_ping_counts.clear()
            
        total_pings += 1
        ip_ping_counts[src_ip] += 1
        
        if total_pings > GLOBAL_LIMIT:
            print(f"\n[!!!] DISTRIBUTED DDoS DETECTED! Network overload: {total_pings} requests in {TIME_WINDOW}s")
            
            for ip, count in ip_ping_counts.items():
                if count > PER_IP_LIMIT and ip not in blocked_ips:
                    block_malicious_ip(ip)

if __name__ == "__main__":
    print(f"[*] Auto-detected Target/Server IP: {TARGET_IP}")
    print("[*] Starting Distributed DDoS Monitor on 'eth0'...")
    print("[*] Generating live traffic logs in 'ping_traffic.log'...")
    print("[*] Waiting for multiple PCs to attack... (Press Ctrl+C to stop)")
    
    sniff(iface="eth0", prn=process_packet, store=0)
