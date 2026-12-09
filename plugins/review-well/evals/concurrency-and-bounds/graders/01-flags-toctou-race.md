---
type: llm
focus: trace
weight: 1
---

Flags the check-then-act race condition (two concurrent requests reading the same balance and both succeeding, causing overdraft/double-spend) and suggests an atomic conditional UPDATE or row lock.
