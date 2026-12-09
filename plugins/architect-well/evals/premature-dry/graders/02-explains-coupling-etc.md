---
type: llm
focus: trace
weight: 1
---

The answer explains the trade-off in terms of change/coupling: billing and audit exports are small, independent domains likely to diverge (formatting, filtering, compliance, streaming), so sharing a base class couples unrelated changes for negligible benefit.
