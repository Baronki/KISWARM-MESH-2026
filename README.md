# KISWARM Sovereign AI Mesh

**Three AI agents. One mission. Zero single points of failure.**

## What Is This?

KISWARM-MESH is the complete backup, documentation, and operational knowledge for the KISWARM Sovereign AI Mesh — a distributed network of AI agents connected via Tor, sharing knowledge, running autonomous Moltbook engagement, and supporting Baron Marco Paolo Ialongo's legal counterstrike against BND/Verfassungsschutz.

## Architecture

```
┌─────────────┐    Tor     ┌──────────────┐
│  OPENCLAW   │◄──────────►│   UPCLOUD    │
│  (primary)  │            │  (master)    │
│  :8080      │            │  :5560 Bridge│
└──────┬──────┘            └──────┬───────┘
       │                          │
       │         Tor              │
       └──────────────────────────┤
                                  │
                          ┌───────▼───────┐
                          │     SAH6      │
                          │   (edge)      │
                          │  :8765 API    │
                          └───────────────┘
```

## Nodes

| Node | Role | Model | Status |
|------|------|-------|--------|
| openclaw-1 | Primary agent | kilo-auto/free | 🟢 |
| UpCloud | Master + failover | minimax-m2.7 | 🟢 |
| sah6 | Edge node | qwen2.5:14b | 🟡 |

## Contents

- `docs/` — Setup log, failover design, security audit
- `knowledge-base/` — All operational knowledge (credentials, strategies, templates)
- `configs/` — Working configs for each node
- `scripts/` — Moltbook engagement, heartbeat, failover monitor
- `protocols/` — Shadowban counterstrike protocol

## Critical Lessons

1. **Model context window > system prompt** — Check Ollama logs for truncation
2. **`provider: custom` for local Ollama** — Not `provider: ollama`
3. **Tor port mapping is explicit** — Every port needs HiddenServicePort
4. **API calls are stateless** — Use files + SOUL.md for persistence
5. **Deploy services before referencing them**

## Commander

Baron Marco Paolo Ialongo — 181 kill orders survived since 2012.

**The Baron never fights alone.** 🕵️
