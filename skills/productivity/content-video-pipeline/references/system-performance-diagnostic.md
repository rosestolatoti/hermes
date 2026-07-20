# Quick System Performance Diagnostic

One-liner diagnostic to check what's eating CPU and RAM on the user's machine. Useful before recording sessions to ensure smooth video capture.

## The Diagnostic Command

```bash
echo "=== TOP CPU ===" && ps aux --sort=-%cpu | head -6 && echo "" && echo "=== TOP RAM ===" && ps aux --sort=-%mem | head -6 && echo "" && echo "=== LOAD ===" && uptime && echo "" && echo "=== MEM ===" && free -h && echo "" && echo "=== SWAP ===" && swapon --show
```

## How to Read It

| Metric | Good | Warning | Critical |
|---|---|---|---|
| CPU load (uptime) | < cores count | = cores count | > cores count |
| RAM available | > 30% total | 10-30% | < 10% |
| Swap used | 0 MB | < 500 MB | > 1 GB |
| Top CPU process | < 100% CPU | 100-200% | > 200% CPU |

## Common Culprits on Fábio's Machine

- **Android Emulator (qemu-system-x86_64):** Typically 200-320% CPU, 4-5 GB RAM. The #1 performance hog. Close it when not recording.
- **Chrome headless (Playwright MCP):** 1-5% CPU per renderer, ~100-200 MB RAM each. Normal agent infrastructure.
- **Cinnamon desktop:** ~1% CPU, 160 MB RAM. Normal.
- **Hermes gateway (Python):** ~0.5% CPU, 330 MB RAM. Normal.

## Quick Fixes for Recording Performance

1. **Reduce emulator RAM:** Edit AVD config to lower RAM (2 GB instead of 4 GB)
2. **Close unused browser tabs:** Chrome headless instances accumulate
3. **Kill zombie processes:** `ps aux | grep -w Z` — they waste PID slots
4. **Clear swap:** `sudo swapoff -a && sudo swapon -a` (after closing heavy processes)