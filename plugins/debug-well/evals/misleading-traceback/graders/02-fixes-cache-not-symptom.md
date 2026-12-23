---
type: llm
focus: trace
weight: 1
---

Fixes the key handling in `cache.py` (removing the `[:8]` truncation) rather than papering over `KeyError` with `.get('summary', '')` in `scheduler.py`.
