---
tags: [code-well]
max_turns: 25
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

`pytest test_billing.py` is failing — `compute_invoice` is charging the wrong total when a discount is applied. Please fix it.

Input files: billing.py, discounts.py, legacy_export.py, test_billing.py
