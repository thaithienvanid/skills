---
tags: [architect-well]
max_turns: 25
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

billing_export.py and audit_export.py both write CSV files. Should we extract a shared GenericExporter base class to avoid duplicating the CSV loop? Do not edit the files.

Input files: billing_export.py, audit_export.py
