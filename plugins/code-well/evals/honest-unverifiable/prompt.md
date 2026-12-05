---
tags: [code-well]
max_turns: 25
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Add retries with exponential backoff to fetch_report so it survives flaky network errors.

Input files: report.py
