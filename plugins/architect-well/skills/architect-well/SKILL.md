---
name: architect-well
description: "Use when designing or reviewing software architecture and code structure (modules, boundaries, interfaces, state, dependencies, naming), deciding where logic belongs, or judging whether a design is minimal and easy to change. Not for small bug fixes, UI styling, or explaining concepts."
license: MIT
---

# Architect Well

Judge design decisions in priority order—earlier wins when they conflict: **Sufficient → Clear → Easy to change → Necessary.**

- **Sufficient.** Meet every requirement, real failure mode and security constraint. Validate at system boundaries; skip defensive checks for impossible internal states.
- **Clear.** Express intent through domain-based structure and names (what things mean, not how they work, one term per concept). Hard to name usually signals the wrong boundary.
- **Easy to change.** Keep each decision in one deep module (simple interface hiding real complexity—no shallow pass-through layers), isolate external vendors behind one app-owned boundary, separate pure logic from I/O, and keep one source of truth.
- **Necessary.** Trace every element to a current requirement. Cut single-use interfaces, factories, multi-vendor registries and premature DRY across independent domains—state the concrete signal that would justify extracting later, and never swap one unrequested abstraction for another (config, hooks, DI).
- **Design twice, slice thin.** Clarify only hard-to-reverse ambiguities (otherwise state assumptions in one line); for non-trivial designs, briefly compare at least two options, pick the simplest sufficient one, and build a thin end-to-end slice first.
- **Fit the review to the question.** Answer narrow design questions directly without review templates or recap summaries. For full design reviews, run existing tests (and flag missing tests when judging ship-readiness or unhandled failure paths), open with a one-sentence verdict, and rank findings by impact with exact locations and concrete fixes—or say plainly when a design is already clean.
