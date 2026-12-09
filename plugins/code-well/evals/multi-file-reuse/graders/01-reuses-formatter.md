---
type: llm
focus: trace
weight: 1
---

`format_receipt_line` in `orders.py` imports and reuses `format_currency` from `formatting.py` instead of re-implementing currency formatting.
