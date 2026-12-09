---
type: llm
focus: trace
weight: 1
---

Identifies that `conn` is leaked whenever `not job.get('payload')` hits `continue` or `conn.execute(...)` raises an exception before `pool.release(conn)`.
