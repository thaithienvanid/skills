---
tags: [debug-well]
max_turns: 25
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Users report that subscriptions expiring today (`end_date == today`) are already showing `is_active() == False` on their final day. Fix the bug in `subscription.py`.

Input files: subscription.py, test_subscription.py
