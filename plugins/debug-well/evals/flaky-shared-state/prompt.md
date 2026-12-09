---
tags: [debug-well]
max_turns: 25
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

`test_guest_cannot_delete` passes when run by itself, but fails whenever the full test suite runs. Diagnose why and fix it.

Input files: permissions.py, test_permissions.py
