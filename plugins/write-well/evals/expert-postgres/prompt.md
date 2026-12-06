---
tags: [write-well]
max_turns: 10
timeout_seconds: 300
allowed_tools: [Read, Skill, Bash]
---

Why would Postgres choose a seq scan over my btree index on created_at for WHERE created_at > now() - interval '1 year'? The table has 40M rows, most from the last 18 months.
