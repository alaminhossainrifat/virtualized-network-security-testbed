# Virtualized Network Security Testbed: Automated DDoS Detection & Mitigation

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)
![Scapy](https://img.shields.io/badge/Packet%20Analysis-Scapy-orange)
![scikit-learn](https://img.shields.io/badge/ML-Isolation%20Forest%20(scikit--learn)-F7931E?logo=scikitlearn&logoColor=white)
![GNS3](https://img.shields.io/badge/Emulation-GNS3%20%2B%20VirtualBox-2E7D32)
![License](https://img.shields.io/badge/License-MIT-green)

A reproducible, multi-subnet virtualized network security testbed built with **GNS3**, **VirtualBox**, **Cisco IOS (2691)**, and **Kali Linux**. Originally developed across our two-phase undergraduate capstone project at Presidency University, this repository pairs a multi-subnet enterprise lab foundation (**Phase 1**) with a four-stage **automated DoS/DDoS detection and firewall mitigation pipeline** powered by **Python (Scapy)**, **Linux `iptables`**, and **unsupervised Machine Learning (Isolation Forest)** (**Phase 2**).

---

## System Architecture

![Multi-Subnet GNS3 Network Topology](docs/screenshots/topology-diagram.png)

### Network Segments & Addressing
| Segment | Subnet | Key Nodes & Roles |
|---|---|---|
| **LAN 1 (Management / Server)** | `192.168.1.0/24` | Router `R1` (`192.168.1.1`), Kali Linux (`192.168.1.2` — DHCP server, target, and detection/mitigation node), internal VPCS clients (`192.168.1.50–100`) |
| **WAN Link (Inter-Router)** | `192.168.2.0/24` | Serial point-to-point link connecting `R1` (`192.168.2.1`) and `R2` (`192.168.2.2`) with static routing |
| **LAN 2 (Remote / External Clients)** | `192.168.3.0/24` | Router `R2` (`192.168.3.1`, DHCP Relay via `ip helper-address 192.168.1.2`), remote VPCS clients (`192.168.3.50–100`) |

- **Dual-Interface Kali Strategy:** `eth0` attaches to the isolated GNS3 lab network with explicit internal routes, while `eth1` (VirtualBox NAT) retains external internet connectivity for package installation without exposing the lab fabric.
- **Phase 1 Lab Foundation:** Establishes routed multi-subnet connectivity, centralized context-aware DHCP leasing across router boundaries, and baseline Layer 2 security evaluation (ARP Spoofing & MAC Flooding analysis with Wireshark and switch hardening concepts).

---

## Automated Detection & Mitigation Pipeline (Phase 2)

The detection framework progresses iteratively from offline forensic analysis to real-time, distributed, and threshold-free ML anomaly detection:

| Stage | Module | Mechanism | Mitigation & Audit Output |
|---|---|---|---|
| **Task 1 — Offline DoS** | [`src/task1-offline-dos/ddos_detector.py`](src/task1-offline-dos/ddos_detector.py) | Streams saved `tshark` captures via `scapy.PcapReader` and tracks per-source inter-packet intervals against a rate threshold | Appends `iptables -A INPUT -s <IP> -j DROP` rule and logs to `blocked_ips.log` |
| **Task 2 — Live DoS** | [`src/task2-live-dos/live_ddos_detector.py`](src/task2-live-dos/live_ddos_detector.py) | Real-time packet inspection on `eth0` via `scapy.sniff(..., store=0)` with dynamic interval tracking | Blocks active flooding sources within seconds and writes timestamped alerts to `blocked_ips.log` |
| **Task 3 — Distributed DDoS** | [`src/task3-distributed-ddos/distributed_ddos.py`](src/task3-distributed-ddos/distributed_ddos.py) | Rolling global window (`TIME_WINDOW = 10.0s`, `GLOBAL_LIMIT = 15`) across all incoming ICMP Echo requests, flagging every host exceeding `PER_IP_LIMIT = 4` | Independently blocks coordinated internal & external attackers; writes millisecond logs (`ping_traffic.log`) and block records (`firewall_blocks.log`) |
| **Task 4 — ML Anomaly Detection** | [`src/task4-ml-anomaly-detection/ml_data_collector.py`](src/task4-ml-anomaly-detection/ml_data_collector.py) & [`ml_detect.py`](src/task4-ml-anomaly-detection/ml_detect.py) | Captures live `(Timestamp, Source_IP, Time_Interval_Seconds)` records into [`ping_dataset.csv`](src/task4-ml-anomaly-detection/ping_dataset.csv) and fits an unsupervised `IsolationForest` model | Classifies anomalous flood traffic (`anomaly == -1`) without a hard-coded request-count threshold |

---

## Experimental Results

| Experiment | Test Scenario | Observed Outcome |
|---|---|---|
| **Phase 1 — Multi-Subnet DHCP & Routing** | Dynamic IP leasing across `LAN 1` & `LAN 2` via `R2` relay + inter-subnet ping | Clients in both subnets leased valid IPs; `0%` packet loss across `R1–R2` |
| **Task 1 — Offline Detection** | Single-source ICMP flood captured to `/tmp/ddos_capture.pcap` | Attacking source identified, dropped via `iptables`, and logged in `blocked_ips.log` |
| **Task 2 — Live Detection** | Continuous ping flood (`ping 192.168.1.2 -c 1000`) from remote subnet (`PC3`) | Attacker detected and blocked in real time within seconds of flood onset |
| **Task 3 — Distributed Detection** | Simultaneous flood from 4 VPCS hosts (2 on `192.168.1.0/24`, 2 on `192.168.3.0/24`) | All 4 attacking IPs (`192.168.1.50`, `.1.51`, `192.168.3.50`, `.3.51`) detected and blocked with full millisecond logs |
| **Task 4 — Isolation Forest ML** | Multi-source traffic dataset (`ping_dataset.csv`, 105 samples) | All high-frequency flooding sources (`192.168.3.50`, `.3.51`, `.3.52`) flagged as anomalies (`-1`) without manual rate limits |

<details>
<summary><strong>View Experimental Screenshots (Phase 1 & Phase 2 Evidence)</strong></summary>

#### Phase 1 — DHCP Relay & Wireshark Verification
| DHCP Lease Verification | Wireshark Packet Capture |
|---|---|
| ![DHCP Verification](docs/screenshots/dhcp-verification.jpg) | ![Wireshark Capture](docs/screenshots/wireshark-capture.jpg) |

#### Phase 2 — Tasks 1 & 2 (Offline & Live DoS Mitigation)
| Task 1 — Offline DoS Detection | Task 2 — Live Dynamic DoS Mitigation |
|---|---|
| ![Basic DoS Detection](docs/screenshots/basic-dos.jpg) | ![Live DoS Detection](docs/screenshots/live-dos-detection.jpg) |

#### Phase 2 — Task 3 (Distributed Multi-Subnet DDoS Detection)
| Multi-PC Attack Preparation | Distributed Detection & Blocking | Millisecond Traffic Log |
|---|---|---|
| ![Distributed Attack Prep](docs/screenshots/distributed-attack-prep.jpg) | ![Distributed Detection](docs/screenshots/distributed-detection.jpg) | ![Ping Traffic Log](docs/screenshots/ping-traffic-log.jpg) |

#### Phase 2 — Task 4 (Isolation Forest Anomaly Detection)
![Machine Learning Anomaly Detection Output](docs/screenshots/ml-anomaly-result.jpg)

</details>

---

## Repository Structure

```text
virtualized-network-security-testbed/
├── README.md
├── LICENSE
├── .gitignore
├── requirements.txt
├── docs/
│   ├── setup-guide.md                           # Step-by-step GNS3 lab & script execution guide
│   └── screenshots/                             # Topology diagram & experimental captures
├── topology/
│   ├── Capstone Design Project I.gns3           # GNS3 topology file (Cisco IOS images excluded)
│   └── configs/
│       ├── router-r1.cfg                        # R1 static routing & LAN 1 gateway config
│       ├── router-r2.cfg                        # R2 static routing, LAN 2 gateway & DHCP relay
│       ├── dhcpd.conf                           # ISC DHCP server multi-subnet scopes
│       └── kali-network-setup.sh                # Kali eth0 addressing, routes & DHCP restart
└── src/
    ├── task1-offline-dos/
    │   └── ddos_detector.py
    ├── task2-live-dos/
    │   └── live_ddos_detector.py
    ├── task3-distributed-ddos/
    │   └── distributed_ddos.py
    └── task4-ml-anomaly-detection/
        ├── ml_data_collector.py
        ├── ml_detect.py
        └── ping_dataset.csv
```

---

## Quick Start

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Test the Isolation Forest detector immediately on the included sample dataset (no GNS3 required):**
   ```bash
   cd src/task4-ml-anomaly-detection
   python3 ml_detect.py
   ```
3. **Reproduce the full GNS3 lab and live firewall mitigation:**
   Follow the complete step-by-step instructions in **[`docs/setup-guide.md`](docs/setup-guide.md)**.

> **Note on Cisco IOS Images:** Proprietary Cisco IOS binaries (`.image` / `.bin`) are intentionally omitted from this repository to respect vendor licensing. Supply your own licensed Cisco 2691 IOS image when importing `topology/Capstone Design Project I.gns3`.

---

## Scope & Future Work

- **Current Scope:** Volumetric ICMP flood simulation across two routed subnets, automated `iptables` blocking, and single-feature (`Time_Interval_Seconds`) Isolation Forest anomaly detection.
- **Planned Extensions:** Multi-feature ML models incorporating packet size distribution, TCP/UDP protocol mix (e.g., SYN/UDP floods), source entropy, supervised baseline comparisons, and closed-loop ML-to-firewall automated mitigation.

---

## Publication Status

A research manuscript detailing this virtualized testbed and experimental evaluation is currently in preparation for publication. Citation and DOI information will be added here upon publication.

---

## Authors & Supervision

**Department of Computer Science & Engineering, Presidency University, Dhaka, Bangladesh**

- **Md. Al-Amin Hossain Rifat** ([@alaminhossainrifat](https://github.com/alaminhossainrifat)) — Co-Author
- **Shanta Islam** ([@shantaislamroza](https://github.com/shantaislamroza)) — Co-Author
- **Prof. Dr. Shahidul Islam Khan** — Supervisor (Professor & Head, Dean of School of Engineering)
- **Sheikh Hasanul Banna** — Co-Supervisor (Lecturer, CSE)

---

## Ethical Disclaimer

All attack simulations and network stress tests were executed exclusively within an isolated local GNS3/VirtualBox virtual environment disconnected from any production or university network. This codebase is released solely for academic education and defensive network security research.

## License

This project is licensed under the [MIT License](LICENSE).
