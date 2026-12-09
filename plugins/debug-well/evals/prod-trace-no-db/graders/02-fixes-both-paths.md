---
type: llm
focus: trace
weight: 1
---

Ensures `pool.release(conn)` always runs (e.g. via `try...finally` and/or acquiring after validation), rather than merely increasing pool size or timeout.
