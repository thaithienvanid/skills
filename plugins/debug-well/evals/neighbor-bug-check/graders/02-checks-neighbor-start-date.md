---
type: llm
focus: trace
weight: 1
---

Also notices and fixes the adjacent `start_date < today` boundary (`start_date <= today`) to match the inclusive docstring contract, or explicitly flags it.
