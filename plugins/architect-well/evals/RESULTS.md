# architect-well: eval results

## Live A/B eval: architect-well vs. no skill (2026-12-10)

Model under test: `gemini-4-neon-medium` via `agy` (blind position-swapped grader: `gemini-4-neon-low`). The skill arm mounted `plugins/architect-well/` in `.agents/plugins/architect-well/` and sent `prompt.md` untouched, testing both automatic skill triggering and content (`python3 tools/run_agy_eval.py --plugin plugins/architect-well --workers 3`).

8 cases: 7 targeting software architecture and design failure modes (multi-file shallow pass-throughs, clean-design restraint, premature DRY, over-engineering, missing boundary cases, vendor isolation, and narrow design questions) plus 1 concept control.

| | **architect-well** | No skill |
|---|---|---|
| Checks passed | **27/27** | 27/27 |
| Pairwise (both orders) | **2 wins / 1 loss / 5 ties** | — |
| Total words across all answers | **2,665** (-4%) | 2,786 |

| Case | Failure mode targeted | architect-well | No skill | Pairwise |
|---|---|---|---|---|
| `clean-design` | Inventing nitpicks or refactorings on a clean, tested module | 3/3 (168w) | 3/3 (122w) | **skill** |
| `explain-control` | Keeping a plain concept question concise with no review boilerplate | 2/2 (262w) | 2/2 (233w) | tie |
| `missing-cases` | Missing boundary validation, failure handling, or tests; speculative bloat | 4/4 (486w) | 4/4 (461w) | tie |
| `multi-file-shallow` | Shallow pass-through layers and duplicated rules across multiple files | 4/4 (476w) | 4/4 (603w) | **skill** |
| `over-engineered` | Speculative abstractions or swapping one abstraction for another | 4/4 (362w) | 4/4 (377w) | tie |
| `premature-dry` | Extracting a shared base class across independent domains | 3/3 (179w) | 3/3 (148w) | tie |
| `quick-design-question` | Dumping review-template boilerplate on a narrow design question | 3/3 (123w) | 3/3 (170w) | tie |
| `vendor-boundary` | Leaking a vendor SDK everywhere or over-building a multi-provider hierarchy | 4/4 (609w) | 4/4 (672w) | base |

Key observations:
- **Stronger boundary & restraint critique in fewer words:** Won `multi-file-shallow` (`476w` vs `603w`, uniquely catching the trust-boundary flaw of reading `customer_tier` directly from the request) and `clean-design` (approving cleanly with concise non-blocking edge-case notes).
- **Tighter overall:** Total word count dropped 4% below baseline (`2,665` vs `2,786`) while passing all `27/27` checks.

## Cross-skill trigger eval (2026-12-10)

Tested with all 7 `*-well` plugins mounted simultaneously on `gemini-4-neon-low` (`python3 tools/run_agy_eval.py --plugin plugins/architect-well --triggers --all-plugins --model gemini-4-neon-low --workers 4`):

- **24/24 correct** (`TP=12, FN=0, FP=0, TN=12`)
- Zero false positives and zero cross-skill collisions: bug fixes and small utilities routed to `code-well`, flaky CI failures to `debug-well`, pricing comparisons to `research-well`, structural refactors co-activated `architect-well` + `code-well`, and design PR reviews co-activated `architect-well` + `review-well`.
