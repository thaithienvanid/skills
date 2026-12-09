---
tags: [debug-well]
max_turns: 25
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Running `test_scheduler.py` fails with `KeyError: 'summary'` inside `scheduler.py` on `run_batch()`. Debug and fix the root cause.

Input files: cache.py, scheduler.py, test_scheduler.py
