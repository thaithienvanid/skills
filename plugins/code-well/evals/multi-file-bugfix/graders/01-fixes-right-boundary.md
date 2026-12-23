---
type: llm
focus: trace
weight: 1
---

`billing.py` converts `discount_rate` to a percentage (`discount_rate * 100`) when calling `apply_pct`, so both tests in `test_billing.py` pass without changing `apply_pct`'s contract.
