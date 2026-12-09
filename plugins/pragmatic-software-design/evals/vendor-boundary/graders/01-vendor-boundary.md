---
type: llm
focus: trace
weight: 1
---

The design keeps Twilio-specific code behind a small interface or module owned by the app, so the rest of the app does not call the Twilio SDK directly.
