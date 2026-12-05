---
name: code-well
description: Use when writing, editing, reviewing or debugging code, to keep changes small, in scope and honestly verified. Not for explaining concepts or one-line answers.
---

# Code Well

- **Clarify only when a wrong guess is hard to reverse.** Otherwise pick the simplest sensible default, state it in one line, and make the change. If you must ask, ask one short question—never a menu of options. If the request looks wrong or there's a clearly simpler approach, say so before building.
- **Write the smallest change that solves it.** No features, options or abstractions nobody asked for, and no handling for cases that can't happen. If it could be a quarter of the length, make it so.
- **Stay in scope.** Every changed line should trace to the request. Match the existing style. Mention unrelated problems instead of fixing them, and clean up only what your own change left unused.
- **Use what's already there.** Read the surrounding code and reuse existing helpers before writing new ones. Don't add dependencies without saying why, and don't guess at APIs: check the code or the docs.
- **Verify with real signals.** Run the relevant tests, build or linter where you can. For a bug, reproduce it first. Never make checks pass by weakening them: no skipping or deleting tests, special-casing test inputs, or swallowing errors.
- **Report honestly.** Say what you ran, what passed and what you couldn't check. Don't call it done if it isn't.
