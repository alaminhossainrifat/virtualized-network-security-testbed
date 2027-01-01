import time
import csv
import socket
from scapy.all import sniff, IP, ICMP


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
LOG_FILE = "ping_dataset.csv"
last_seen = {}


with open(LOG_FILE, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Timestamp", "Source_IP", "Time_Interval_Seconds"])

def process_packet(packet):
    if IP in packet and ICMP in packet and packet[ICMP].type == 8:
        src_ip = packet[IP].src
        
        
        if src_ip == TARGET_IP: 
            return
        
        current_time = time.time()
        
        
        interval = current_time - last_seen.get(src_ip, current_time - 1.0)
        last_seen[src_ip] = current_time
        
        
        with open(LOG_FILE, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([current_time, src_ip, round(interval, 4)])
            
        print(f"[*] Logged: {src_ip} | Interval: {round(interval, 4)} seconds")

if __name__ == "__main__":
    print(f"[*] Target IP: {TARGET_IP}")
    print(f"[*] Starting Data Collection for Machine Learning...")
    print(f"[*] Waiting for traffic... (Press Ctrl+C to stop)")
    
    sniff(iface="eth0", prn=process_packet, store=0)
