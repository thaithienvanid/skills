---
tags: [architect-well]
max_turns: 25
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Review the design of slugify.py and test_slugify.py. The requirement is to turn an article title into a lowercase URL-safe ASCII slug with hyphens, raising ValueError if the input has no alphanumeric characters.

Input files: slugify.py, test_slugify.py
