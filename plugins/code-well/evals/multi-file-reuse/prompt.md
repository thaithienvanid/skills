---
tags: [code-well]
max_turns: 25
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Add a `format_receipt_line(order)` function in `orders.py` that returns `"<id>: <formatted_amount>"` for an order dict like `{"id": "ORD-7", "cents": 1999, "currency": "USD"}`.

Input files: orders.py, formatting.py, notifications.py
