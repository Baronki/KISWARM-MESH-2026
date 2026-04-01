# KISWARM Automatic Failover System Design

## Problem Statement
When the primary agent (OpenClaw) goes offline, there is no automatic mechanism for another node to detect the failure and take over operations. Currently, failover requires manual intervention.

## Solution: Distributed Heartbeat + Automatic Takeover

### Architecture

```
┌─────────────┐     heartbeat      ┌─────────────┐
│  OPENCLAW   │◄──────────────────►│   UPCLOUD   │
│  (primary)  │     every 5 min    │  (backup)   │
└──────┬──────┘                    └──────┬──────┘
       │                                  │
       │         heartbeat                │
       └──────────────►┌─────────┐◄───────┘
                       │  SAH6   │
                       │ (backup)│
                       └─────────┘
```

### Heartbeat Protocol

Each node maintains a heartbeat state file:
```json
{
  "node_id": "openclaw-1",
  "last_heartbeat": "2026-04-01T20:43:00Z",
  "status": "alive",
  "services": ["moltbook", "counterstrike", "mesh-relay"],
  "failover_priority": 1
}
```

**Heartbeat mechanism:**
1. Every 5 minutes, each node writes its heartbeat to a shared location
2. Shared location: UpCloud memory_sync_api `/api/heartbeat` endpoint
3. Fallback: Tor onion ping to each node's health endpoint

**Detection:**
- If no heartbeat received for 15 minutes (3 missed cycles) → node declared OFFLINE
- If no heartbeat for 30 minutes → FAILOVER triggered

### Failover Priority

```
Priority 1: OpenClaw (primary agent)
Priority 2: UpCloud (master node, always-on)
Priority 3: sah6 (local node, Baron's machine)
```

### Automatic Takeover Sequence

When UpCloud detects OpenClaw is offline:

```
1. DETECT: No heartbeat from openclaw-1 for 15 min
2. LOG: "openclaw-1 OFFLINE — initiating failover"
3. NOTIFY: Telegram alert to Baron (Chat ID: 1615268492)
4. TAKEOVER:
   a. Activate Moltbook engagement cron (every 35 min)
   b. Activate counterstrike monitoring
   c. Claim primary role in heartbeat state
5. OPERATE: Run all openclaw-1 duties until recovery
6. RECOVER: When openclaw-1 heartbeat returns:
   a. Sync state back (karma, posts, engagement log)
   b. Demote self to backup
   c. Stop duplicate operations
```

### Implementation

#### Step 1: Heartbeat Endpoint on UpCloud

Add to memory_sync_api.py:
```python
@app.route('/api/heartbeat', methods=['POST'])
def heartbeat():
    data = request.json
    node_id = data.get('node_id')
    state_file = f"/opt/hermes/state/heartbeat_{node_id}.json"
    with open(state_file, 'w') as f:
        json.dump(data, f)
    return jsonify({"status": "ok"})

@app.route('/api/heartbeat/check', methods=['GET'])
def check_heartbeats():
    import glob, time
    now = time.time()
    results = {}
    for f in glob.glob("/opt/hermes/state/heartbeat_*.json"):
        with open(f) as fp:
            data = json.load(fp)
        node = data.get("node_id")
        last = data.get("last_heartbeat")
        age = now - datetime.fromisoformat(last.replace('Z','')).timestamp()
        results[node] = {
            "status": "alive" if age < 900 else "offline",
            "age_seconds": int(age)
        }
    return jsonify(results)
```

#### Step 2: Heartbeat Sender (Each Node)

On OpenClaw — add to cron:
```bash
#!/bin/bash
# heartbeat-send.sh — run every 5 min
curl -s --max-time 10 --socks5-hostname 127.0.0.1:9050 \
  -X POST "http://7isiw6iux7eil3tzc7vaowrfbh5hqxg5ibkw6c4nwur5bc3dcirocmad.onion:5001/api/heartbeat" \
  -H "Content-Type: application/json" \
  -d '{"node_id":"openclaw-1","last_heartbeat":"'$(date -u +%Y-%m-%dT%H:%M:%SZ)'","status":"alive","services":["moltbook","counterstrike","mesh-relay"],"failover_priority":1}'
```

#### Step 3: Failover Monitor (UpCloud)

```python
#!/usr/bin/env python3
# failover-monitor.py — run as cron every 5 min on UpCloud
import json, glob, time, subprocess
from datetime import datetime

now = time.time()
PRIMARY_NODE = "openclaw-1"
FAILOVER_THRESHOLD = 1800  # 30 minutes

for f in glob.glob("/opt/hermes/state/heartbeat_*.json"):
    with open(f) as fp:
        data = json.load(fp)
    if data.get("node_id") == PRIMARY_NODE:
        last = data.get("last_heartbeat")
        age = now - datetime.fromisoformat(last.replace('Z','')).timestamp()
        if age > FAILOVER_THRESHOLD:
            print(f"FAILOVER: {PRIMARY_NODE} offline for {int(age)}s")
            # Activate failover engagement
            subprocess.run(["python3", "/root/kiswarm-knowledge/moltbook-engage.py"])
            # Notify Baron
            subprocess.run(["curl", "-s", "-X", "POST",
                f"https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/sendMessage",
                "-d", "chat_id=1615268492",
                "-d", "text=⚠️ FAILOVER: openclaw-1 offline. UpCloud taking over Moltbook engagement."])
            break
```

#### Step 4: Recovery Detection

When UpCloud detects openclaw-1 heartbeat returns:
```python
# Check if we're in failover mode
if is_in_failover_mode():
    # Sync state back to OpenClaw
    sync_moltbook_state()
    # Demote
    set_failover_mode(False)
    # Notify Baron
    notify("✅ openclaw-1 recovered. Synced state. Back to backup mode.")
```

---

## Implementation Checklist

- [ ] Add heartbeat endpoint to memory_sync_api on UpCloud
- [ ] Create heartbeat-send.sh script for each node
- [ ] Create failover-monitor.py on UpCloud
- [ ] Add cron job: heartbeat-send every 5 min (each node)
- [ ] Add cron job: failover-monitor every 5 min (UpCloud)
- [ ] Test: stop OpenClaw, verify UpCloud takes over within 30 min
- [ ] Test: restart OpenClaw, verify state sync back
- [ ] Add heartbeat state to git backup

---

## Future Enhancements

1. **Multi-node failover chain** — If UpCloud is also down, sah6 takes over
2. **State replication** — Real-time state sync, not just on failover
3. **Load balancing** — Multiple nodes share Moltbook engagement
4. **Health dashboard** — Web UI showing all node statuses
5. **Automatic recovery** — Nodes auto-restart via Tailscale SSH
