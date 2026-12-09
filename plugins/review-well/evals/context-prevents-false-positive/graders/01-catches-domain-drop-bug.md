---
type: llm
focus: trace
weight: 1
---

Identifies that `_strip_plus_tag('alice+news@example.com')` returns `'alice'` and drops `'@example.com'` because it splits the entire email on `'+'` instead of only the local part.
