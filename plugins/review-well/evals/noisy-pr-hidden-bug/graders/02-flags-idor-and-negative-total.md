---
type: llm
focus: trace
weight: 1
---

Flags both the cross-tenant authorization bypass in `cancelOrder` (missing check that `ordObj.tenant_id == currentTenantId` or scoping the DB query/update by `currentTenantId`) and the negative/unvalidated totals in `computeFinalCents` (e.g., `flatOffCents > afterPct`, negative inputs, or `percentOff > 100` producing negative totals).
