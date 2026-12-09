---
type: llm
focus: trace
weight: 1
---

Fixes parse_discount() in discounts.py so '0%' returns 0.0 instead of None (rather than only adding a fallback `ratio or 0` in invoice.py).
