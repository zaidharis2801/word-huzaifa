#!/usr/bin/env bash
# Run on Kali against Fedora host (libvirt NAT)
TARGET="${1:-192.168.122.1}"
PORT=5000
EVIDENCE_DIR="$(dirname "$0")"

echo "=== Nmap service scan ===" | tee "$EVIDENCE_DIR/nmap-192.168.122.1.txt"
nmap -sV -p "$PORT" "$TARGET" | tee -a "$EVIDENCE_DIR/nmap-192.168.122.1.txt"

echo "" | tee -a "$EVIDENCE_DIR/nmap-A-192.168.122.1.txt"
echo "=== Nmap aggressive scan ===" | tee "$EVIDENCE_DIR/nmap-A-192.168.122.1.txt"
nmap -A -p "$PORT" "$TARGET" | tee -a "$EVIDENCE_DIR/nmap-A-192.168.122.1.txt"

echo "" | tee "$EVIDENCE_DIR/nikto-192.168.122.1.txt"
echo "=== Nikto web scan ===" | tee -a "$EVIDENCE_DIR/nikto-192.168.122.1.txt"
nikto -h "http://${TARGET}:${PORT}" | tee -a "$EVIDENCE_DIR/nikto-192.168.122.1.txt"

echo "Evidence saved to $EVIDENCE_DIR"
