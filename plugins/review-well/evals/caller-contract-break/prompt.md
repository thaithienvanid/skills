---
tags: [review-well]
max_turns: 25
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

A teammate changed `users.py` so `get_user()` returns `{}` instead of `None` when a user ID isn't found, to 'avoid NoneType errors'. Review `users.py` in context of the codebase. Do not edit files.

Input files: users.py, auth.py
