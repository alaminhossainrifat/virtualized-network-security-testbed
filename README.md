# Virtualized Network Security Testbed: Automated DDoS Detection & Mitigation

A reproducible, multi-subnet virtualized network security testbed built with **GNS3**, **VirtualBox**, **Cisco IOS**, and **Kali Linux** for simulating, detecting, and automatically mitigating DoS/DDoS attacks using **Python (Scapy)**, **Linux `iptables`**, and **Machine Learning (Isolation Forest)**.

> **Note:** This repository is being populated incrementally across our two-phase capstone implementation. Full architecture diagrams, evaluation results, and setup documentation will be finalized alongside the remaining modules.

## Project Scope

- **Phase 1 — Multi-Subnet Lab Foundation:** Dual-LAN enterprise topology (`192.168.1.0/24` and `192.168.3.0/24`) interconnected via Cisco IOS routers (`R1`, `R2`), centralized `isc-dhcp-server` on Kali Linux with DHCP Relay (`ip helper-address`), and Layer 2 security evaluation.
- **Phase 2 — Automated DDoS Detection & Mitigation:**
  1. **Task 1:** Offline `.pcap` traffic analysis (`PcapReader`) with automated `iptables` blocking and audit logging.
  2. **Task 2:** Live real-time packet sniffing (`scapy.sniff`) and dynamic firewall mitigation.
  3. **Task 3:** Multi-subnet distributed DDoS detection using a global rolling time-window model with millisecond-level traffic logging.
  4. **Task 4:** Unsupervised Machine Learning anomaly detection using **Isolation Forest** (`scikit-learn`) on inter-packet time intervals.

## Repository Structure

```text
virtualized-network-security-testbed/
├── README.md
├── LICENSE
├── .gitignore
├── requirements.txt
├── docs/                           # Setup guide & verification screenshots
├── topology/                       # GNS3 topology & Cisco/DHCP/Kali configs
└── src/                            # Phase 2 Python detection & ML pipeline
```

## Prerequisites

- **GNS3** (with Cisco IOS router image — *proprietary IOS binaries are not included in this repository*)
- **VirtualBox** with a **Kali Linux** VM (`isc-dhcp-server`, `tshark`, `iptables`, Python 3)
- Python dependencies:
  ```bash
  pip install -r requirements.txt
  ```

## Authors & Supervision

**Department of Computer Science & Engineering, Presidency University, Dhaka, Bangladesh**

- **Md. Al-Amin Hossain Rifat** — Co-Author
- **Shanta Islam** — Co-Author
- **Prof. Dr. Shahidul Islam Khan** — Supervisor (Professor & Head, Dean of School of Engineering)
- **Sheikh Hasanul Banna** — Co-Supervisor (Lecturer, CSE)

## Publication Status

A research manuscript based on this testbed and experimental evaluation is currently in preparation for publication. Citation details will be added once published.

## Ethical Disclaimer

All attack simulations (ARP Spoofing, MAC Flooding, and ICMP DoS/DDoS floods) were conducted exclusively inside an isolated virtual GNS3/VirtualBox lab environment with no connection to any production network. This repository is provided strictly for educational and defensive security research purposes.
