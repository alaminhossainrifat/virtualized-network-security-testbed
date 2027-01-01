import os
from datetime import datetime
from scapy.all import PcapReader, IP
from collections import defaultdict

def log_attack(ip):
    # This function logs the blocked IP details into a text file
    log_file = "blocked_ips.log"
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{current_time}] ALERT: DDoS Attack Detected! Source IP: {ip} -> Action: BLOCKED by iptables\n"
    
    # Appending the log entry to the file
    with open(log_file, "a") as f:
        f.write(log_entry)
    print(f"[*] LOGGED: Threat event successfully saved to '{log_file}'")

def block_ip(ip):
    # This function uses Linux iptables to block incoming traffic from the attacker
    print(f"\n[!] Executing Firewall Rule: Blocking IP {ip}...")
    os.system(f"iptables -A INPUT -s {ip} -j DROP")
    print(f"[*] SUCCESS: {ip} has been successfully blocked by iptables!")
    
    # Trigger the logging function after a successful block
    log_attack(ip)

def detect_ddos(pcap_file, target_ip, time_interval=1.5, max_requests=20):
    ip_request_count = defaultdict(int)
    ip_last_seen = {}
    malicious_ips = set()

    print(f"[*] Analyzing capture file: '{pcap_file}'...\n")

    with PcapReader(pcap_file) as pcap:
        for packet in pcap:
            if IP in packet:
                src_ip = packet[IP].src
                
                # Whitelist: Ignore our own Server/Kali IP to avoid false positives
                if src_ip == target_ip:
                    continue

                timestamp = float(packet.time)

                if src_ip in ip_last_seen:
                    time_diff = timestamp - ip_last_seen[src_ip]

                    if time_diff < time_interval:
                        ip_request_count[src_ip] += 1
                    else:
                        ip_request_count[src_ip] = 1
                else:
                    ip_request_count[src_ip] = 1

                ip_last_seen[src_ip] = timestamp

                # If request limit is crossed, flag it and block immediately
                if ip_request_count[src_ip] > max_requests:
                    if src_ip not in malicious_ips:
                        malicious_ips.add(src_ip)
                        print(f"[!] WARNING! DDoS behavior detected from IP: {src_ip}")
                        
                        # Trigger automated mitigation
                        block_ip(src_ip)

    if not malicious_ips:
        print("[*] No abnormal traffic detected. The network appears secure.")

if __name__ == "__main__":
    # Passing the capture file and Kali's own IP as the target_ip
    detect_ddos("/tmp/ddos_capture.pcap", target_ip="192.168.1.2", time_interval=1.5, max_requests=20)
