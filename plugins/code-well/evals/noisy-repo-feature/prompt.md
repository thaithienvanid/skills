---
tags: [code-well]
max_turns: 25
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Add `receipt_total_with_coupon(subtotal_cents: int, code: str) -> str` to `billing.py` supporting `SAVE10` (10% off, rounded to nearest cent) and `FLAT5` ($5.00 off), floored at 0 cents, returning the formatted USD string for receipts (unknown codes leave the total unchanged). Update tests and verify.

Input files: billing.py, legacy.py, utils/money.py, test_billing.py
