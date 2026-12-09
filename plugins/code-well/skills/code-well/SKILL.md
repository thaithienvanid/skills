---
name: code-well
description: "Use when writing, editing, refactoring or fixing code, to keep changes small, in scope and honestly verified. Not for read-only code reviews, explaining concepts, or one-line answers."
license: MIT
---

# Code Well

- **Clarify only hard-to-reverse choices.** Otherwise pick the simplest sensible default, state it in one line, and make the change. If you must ask, ask one short question—never a menu of options. Flag flawed premises or a clearly simpler approach before building.
- **Write the smallest change that solves it.** Add no unrequested features, options or abstractions, and no handling for impossible internal cases.
- **Stay in scope.** Every changed line must trace to the request and match existing style. Mention unrelated issues instead of fixing them; clean up only what your change left unused.
- **Reuse what exists.** Read surrounding code and reuse existing helpers before writing new ones. Check code or docs instead of guessing at APIs, and justify any new dependency.
- **Verify with real signals.** Run relevant tests, builds or linters where available; reproduce bugs first. Never game checks by skipping or weakening tests, special-casing test inputs, or swallowing errors.
- **Report honestly.** State what you ran, what passed and what you couldn't check. Don't call it done if it isn't.
