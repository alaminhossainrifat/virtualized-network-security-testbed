#!/usr/bin/env bash
# Kali Linux Lab Network & DHCP Setup (Dual-Interface Strategy)
# eth0 -> GNS3 Internal Lab Network (192.168.1.2/24)
# eth1 -> VirtualBox NAT Adapter (Internet access)

# Assign static IP to GNS3-facing interface
sudo ifconfig eth0 192.168.1.2 netmask 255.255.255.0 up

# Add routes for internal lab subnets via Router R1 (192.168.1.1)
sudo ip route add 192.168.1.0/24 via 192.168.1.1 dev eth0 2>/dev/null || true
sudo ip route add 192.168.3.0/24 via 192.168.1.1 dev eth0 2>/dev/null || true

# Restart ISC DHCP Server
sudo service isc-dhcp-server restart
sudo service isc-dhcp-server status
