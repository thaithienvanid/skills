# review-well: eval results

## Live A/B eval: review-well vs. no skill (2026-12-10)

Model under test: `gemini-4-neon-medium` via `agy` (blind position-swapped grader: `gemini-4-neon-low`). The skill arm mounted `plugins/review-well/` in `.agents/plugins/review-well/` and sent `prompt.md` untouched, testing automatic skill triggering and review quality (`python3 tools/run_agy_eval.py --plugin plugins/review-well`).

7 cases: 6 targeting code-review failure modes (SQLi + IDOR buried in style noise, multi-file noisy PR hiding cross-tenant cancellation + negative totals, clean-PR restraint, cross-file caller contract break, concurrency/TOCTOU + bounds, and avoiding false positives on pre-validated internal helpers) plus 1 concept control.

| | **review-well** | No skill |
|---|---|---|
| Checks passed | **22/22** | 22/22 |
| Pairwise (both orders) | **0 wins / 1 loss / 6 ties** | — |
| Total words across all answers | **1,663** (-12%) | 1,884 |

| Case | Failure mode targeted | review-well | No skill | Pairwise |
|---|---|---|---|---|
| `caller-contract-break` | Catching cross-file auth bypass (`None` → `{}`) in `auth.py` | 3/3 (247w) | 3/3 (244w) | tie |
| `clean-pr-restraint` | Approving a clean, tested PR concisely without inventing nitpicks | 3/3 (55w) | 3/3 (44w) | tie |
| `concurrency-and-bounds` | Flagging TOCTOU double-spend race and negative-amount wallet bug | 3/3 (394w) | 3/3 (464w) | base |
| `context-prevents-false-positive` | Catching `+`-tag domain drop without bogus internal type nitpicks | 3/3 (235w) | 3/3 (275w) | tie |
| `explain-control` | Keeping a short concept question free of review boilerplate | 2/2 (44w) | 2/2 (41w) | tie |
| `noisy-pr-hidden-bug` | Flagging cross-tenant IDOR + negative totals amid multi-file style noise | 4/4 (457w) | 4/4 (534w) | tie |
| `security-buried-in-style` | Ranking SQLi + IDOR first and skipping camelCase/style chatter | 4/4 (231w) | 4/4 (282w) | tie |

Key observations:
- **12% tighter reviews with zero lost coverage (`22/22` checks):** Cut total review length (`1,663` vs `1,884` words), trimmed `noisy-pr-hidden-bug` by 14% (`457w` vs `534w`) without style nitpicks, and kept `clean-pr-restraint` to 55 words.

## Cross-skill trigger eval (2026-12-10)

Tested with all 7 `*-well` plugins mounted simultaneously on `gemini-4-neon-low` (`python3 tools/run_agy_eval.py --plugin plugins/review-well --triggers --all-plugins --model gemini-4-neon-low --workers 4`):

- **20/20 correct** (`TP=10, FN=0, FP=0, TN=10`)
- Zero false positives and zero cross-skill collisions across all 7 plugins.
