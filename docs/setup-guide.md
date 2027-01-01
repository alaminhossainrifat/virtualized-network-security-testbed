# Lab Setup & Execution Guide

This guide walks through reproducing the multi-subnet GNS3 network environment (Phase 1) and running all four automated DDoS detection and Machine Learning stages (Phase 2).

> **Safety Notice:** Run all experiments exclusively inside an isolated GNS3/VirtualBox lab with no bridge to any production or campus network.

---

## 1. Prerequisites

| Component | Requirement |
|---|---|
| **GNS3** | GNS3 GUI + GNS3 VM (v2.2 or newer) |
| **VirtualBox** | Hosting the GNS3 VM and Kali Linux VM |
| **Router IOS Image** | Cisco 2691 IOS image (e.g., `c2691-adventerprisek9-mz.124-15.T14.image`) — *not included in this repository due to Cisco licensing* |
| **Kali Linux VM** | Dual-adapter setup: `eth0` (Generic Driver → GNS3 lab) and `eth1` (NAT → Internet) |
| **System Tools (Kali)** | `isc-dhcp-server`, `tshark` / Wireshark, `iptables`, Python 3 |

Install Python dependencies on Kali Linux:

```bash
pip install -r requirements.txt
```

---

## 2. Phase 1 — Multi-Subnet Topology & DHCP Setup

### 2.1 Import Topology & Configure Routers
1. Open `topology/Capstone Design Project I.gns3` in GNS3 (ensure your Cisco 2691 IOS image and Kali Linux VirtualBox VM are registered in GNS3 Preferences).
2. Start all nodes (`R1`, `R2`, switches, VPCS clients, and Kali Linux).
3. Apply the router configurations via each router's console:
   - **Router R1 (LAN 1 Gateway — `192.168.1.1/24`):** apply `topology/configs/router-r1.cfg`
   - **Router R2 (LAN 2 Gateway — `192.168.3.1/24` + DHCP Relay):** apply `topology/configs/router-r2.cfg`

### 2.2 Configure Kali Linux Network & ISC DHCP Server
1. Copy `topology/configs/dhcpd.conf` to `/etc/dhcp/dhcpd.conf` on Kali Linux and set `INTERFACESv4="eth0"` in `/etc/default/isc-dhcp-server`.
2. Configure `eth0`, internal subnet routes, and restart the DHCP service:

```bash
bash topology/configs/kali-network-setup.sh
```

### 2.3 Verify Connectivity & DHCP Relay
1. *(Optional)* Right-click the link between `R2` and `Switch2` in GNS3 → **Start capture** and apply the Wireshark filter `bootp` (or `dhcp`).
2. On a LAN 1 VPCS (e.g., `PC1`) and a LAN 2 VPCS (e.g., `PC3`), request dynamic IPs:
   ```text
   ip dhcp
   ```
   - LAN 1 hosts should lease an IP in `192.168.1.50–100`.
   - LAN 2 hosts should lease an IP in `192.168.3.50–100` via R2's `ip helper-address 192.168.1.2`.
3. Confirm end-to-end inter-subnet connectivity from a LAN 2 host to Kali:
   ```text
   ping 192.168.1.2
   ```

---

## 3. Phase 2 — DDoS Detection & ML Execution

Before starting each test on Kali Linux, confirm DHCP is running and flush any previous firewall rules from earlier runs:

```bash
sudo service isc-dhcp-server restart
sudo iptables -F
```

### Task 1 — Offline DoS Detection (`.pcap` Analysis)
1. Capture incoming traffic on `eth0` to `/tmp/ddos_capture.pcap`:
   ```bash
   sudo tshark -i eth0 -w /tmp/ddos_capture.pcap
   ```
2. From a VPCS node (e.g., `PC3`), generate a burst of ICMP traffic toward Kali (`192.168.1.2`), then stop `tshark` (`Ctrl+C`).
3. Run the offline detector:
   ```bash
   sudo python3 src/task1-offline-dos/ddos_detector.py
   ```
4. Verify the firewall block rule and generated audit log:
   ```bash
   sudo iptables -L INPUT -v -n
   cat blocked_ips.log
   ```

### Task 2 — Live/Dynamic DoS Detection & Real-Time Mitigation
1. Reset firewall rules (`sudo iptables -F`) and start the live monitor on Kali:
   ```bash
   sudo python3 src/task2-live-dos/live_ddos_detector.py
   ```
2. Launch a continuous ping flood from a VPCS node:
   ```text
   ping 192.168.1.2 -c 1000
   ```
3. Once the request threshold is crossed, the script automatically inserts an `iptables` `DROP` rule and records the event in `blocked_ips.log`.

### Task 3 — Distributed Multi-Subnet DDoS Detection
1. Flush previous rules (`sudo iptables -F`) and launch the distributed monitor:
   ```bash
   sudo python3 src/task3-distributed-ddos/distributed_ddos.py
   ```
2. Simultaneously initiate ICMP floods from multiple VPCS nodes across both subnets (e.g., `PC1`, `PC6` on `192.168.1.0/24` and `PC3`, `PC5` on `192.168.3.0/24`).
3. Inspect the millisecond-precision traffic log and firewall block log:
   ```bash
   cat ping_traffic.log
   cat firewall_blocks.log
   ```

> **Technical Note:** Even after `iptables` drops traffic from blocked IPs at Layer 3, `scapy.sniff()` operates at Layer 2 (Data Link) and will continue observing raw frames arriving at `eth0` prior to kernel filtering. Confirm enforcement with `sudo iptables -L INPUT -v -n` (dropped packet counters will increment).

### Task 4 — Unsupervised ML Anomaly Detection (Isolation Forest)
1. **Option A — Collect fresh traffic data on Kali:**
   ```bash
   cd src/task4-ml-anomaly-detection
   sudo python3 ml_data_collector.py
   ```
   Generate a mix of normal slow pings and rapid flood pings from VPCS nodes, then press `Ctrl+C` to save `ping_dataset.csv`.
2. **Option B — Run directly on the included sample dataset (`ping_dataset.csv`):**
   ```bash
   cd src/task4-ml-anomaly-detection
   python3 ml_detect.py
   ```
   The Isolation Forest model evaluates inter-packet intervals (`Time_Interval_Seconds`) and prints all rows flagged as anomalies (`anomaly == -1`).

---

## 4. Post-Test Cleanup

After finishing experiments, clear the lab firewall rules on Kali Linux:

```bash
sudo iptables -F
```
