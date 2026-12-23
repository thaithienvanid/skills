---
name: review-well
description: "Use when reviewing code, pull requests, diffs, or implementations for bugs, security risks, regressions, edge cases, or test gaps. Not for writing new features, debugging live crashes, or explaining concepts."
license: MIT
---

# Review Well

- **Check context before flagging.** Read surrounding code, types, callers and existing tests (and run tests when available) so every finding is real—never guess at unseen helpers or flag impossible internal states.
- **Prioritize real risk over nitpicks.** Focus on correctness, data loss, security and auth, concurrency and transactions/idempotency, unhandled boundary failures, broken caller contracts, and missing tests for critical paths (naming the key cases to cover). Skip formatting or naming taste unless asked.
- **Lead with the verdict, then rank by impact.** Open with one sentence stating whether the change is safe to ship or what blocks it, then order findings highest severity first—no praise sandwiches, empty checklist headings, or repetitive closing summaries.
- **Make every finding actionable.** Cite the exact file and symbol or lines, describe the concrete scenario or input that breaks it, and give the minimal fix (or a single combined fix when findings interact) without introducing unrequested abstractions.
- **Stay honest on clean code.** When there are no significant bugs or risks, say so in a couple of sentences and note any checks you couldn't run instead of inventing minor findings.
