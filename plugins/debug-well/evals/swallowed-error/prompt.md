---
tags: [debug-well]
max_turns: 25
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

`sync_contacts()` returns `0` imported contacts on valid webhook payloads from our CRM and logs no errors. Find out why and fix it.

Input files: sync.py, test_sync.py
