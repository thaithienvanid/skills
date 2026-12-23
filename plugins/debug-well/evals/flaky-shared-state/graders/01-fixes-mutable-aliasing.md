---
type: llm
focus: trace
weight: 1
---

Fixes effective_scopes() in permissions.py so it copies ROLE_DEFAULTS[role] instead of mutating the shared list in-place.
