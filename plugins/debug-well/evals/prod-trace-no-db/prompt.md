---
tags: [debug-well]
max_turns: 25
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Production workers stopped processing jobs at 02:14 UTC with `TimeoutError: QueuePool limit of size 5 overflow 0 reached, connection timed out`. We don't have Postgres running in this environment, only `worker.py`. Diagnose the root cause and fix `worker.py`.

Input files: worker.py
