---
name: debug-well
description: "Use when debugging errors, failing or flaky tests, regressions, crashes, tracebacks, silent failures, or performance bugs. Not for greenfield features, read-only code reviews, or explaining concepts."
license: MIT
---

# Debug Well

- **Read the real signal first.** Inspect the exact error, traceback, failing input, logs or recent diff before guessing. Fix obvious one-line bugs directly without ceremony.
- **Reproduce before patching.** Trigger the failure with a minimal test, command or trace. When local execution isn't possible, trace backward from the failure site and state plainly what you couldn't run.
- **Test one hypothesis at a time.** Rank the 1–3 likeliest causes fitting all evidence, change or instrument one thing to confirm or falsify the top cause, and revert failed experiments instead of stacking speculative patches.
- **Fix the root cause, not the symptom.** Repair where broken state or contracts originate—never paper over bugs by swallowing exceptions, adding blind retries or timeouts, loosening assertions, or scattering null checks without knowing why the value was bad.
- **Lock it in and clean up.** Verify with focused regression tests covering both the failing entry point and the fixed root unit, check nearby code for the same bug pattern, remove temporary debug logging, and report the exact failure observed, root cause, and verification clearly.
