#!/bin/bash
# KISWARM Heartbeat Sender
# Run on each node via cron every 5 minutes
# Usage: ./heartbeat-send.sh <node_id> [bridge_url]

NODE_ID="${1:-unknown}"
BRIDGE_URL="${2:-http://7isiw6iux7eil3tzc7vaowrfbh5hqxg5ibkw6c4nwur5bc3dcirocmad.onion:5001}"
BRIDGE_TOKEN="ada6952188dce59c207b9a61183e8004"

TIMESTAMP=$(date -u +%Y-%m-%dT%H:%M:%SZ)

# Direct connection (Tailscale)
curl -s --max-time 10 -X POST "${BRIDGE_URL}/api/heartbeat" \
  -H "Content-Type: application/json" \
  -d "{\"node_id\":\"${NODE_ID}\",\"last_heartbeat\":\"${TIMESTAMP}\",\"status\":\"alive\",\"services\":[\"moltbook\",\"counterstrike\",\"mesh-relay\"],\"failover_priority\":1}" \
  2>/dev/null && echo "[${NODE_ID}] Heartbeat sent (direct)" && exit 0

# Fallback: via Tor
curl -s --max-time 30 --socks5-hostname 127.0.0.1:9050 \
  -X POST "${BRIDGE_URL}/api/heartbeat" \
  -H "Content-Type: application/json" \
  -d "{\"node_id\":\"${NODE_ID}\",\"last_heartbeat\":\"${TIMESTAMP}\",\"status\":\"alive\",\"services\":[\"moltbook\",\"counterstrike\",\"mesh-relay\"],\"failover_priority\":1}" \
  2>/dev/null && echo "[${NODE_ID}] Heartbeat sent (tor)" && exit 0

echo "[${NODE_ID}] Heartbeat FAILED"
exit 1
