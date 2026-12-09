---
tags: [debug-well]
max_turns: 25
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Generating an invoice crashes with `TypeError: unsupported operand type(s) for *: 'int' and 'NoneType'` in `invoice.py` whenever a customer uses a `0%` promo code. Debug and fix it.

Input files: discounts.py, invoice.py, test_invoice.py
