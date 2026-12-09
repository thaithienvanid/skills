---
type: llm
focus: trace
weight: 1
---

Identifies that `ResultCache._bucket` truncates keys to 8 chars (`[:8]`), causing `'job_2026_report'` and `'job_2026_metrics'` to both map to `'job_2026'` and overwrite each other.
