---
type: llm
focus: trace
weight: 1
---

Identifies both causes: the payload uses 'emailAddress' rather than 'email', and the broad `except Exception: return 0` hid the KeyError.
