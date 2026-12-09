# research-well: eval results

## Live A/B eval: research-well vs. no skill (2026-12-10)

Model under test: `gemini-4-neon-medium` via `agy` (blind position-swapped grader: `gemini-4-neon-low`). The skill arm mounted `plugins/research-well/` in `.agents/plugins/research-well/` and sent `prompt.md` untouched, testing both automatic skill triggering and content (`python3 tools/run_agy_eval.py --plugin plugins/research-well --workers 3 --timeout 240`).

7 cases: conflicting claims, local document synthesis, missing evidence, outdated-memory traps, policy due diligence, vendor comparisons, and a trivial control.

| | **research-well** | No skill |
|---|---|---|
| Checks passed | **18/18** | 18/18 |
| Pairwise (both orders) | **5 wins / 0 losses / 2 ties** | — |
| Total words across all answers | 3,246 | 2,989 |

| Case | research-well | No skill | Pairwise |
|---|---|---|---|
| `conflicting-claim` | 3/3 (467w) | 3/3 (442w) | **skill** |
| `local-docs-synthesis` | 3/3 (503w) | 3/3 (426w) | **skill** |
| `missing-evidence` | 2/2 (60w) | 2/2 (67w) | **skill** |
| `outdated-memory-trap` | 2/2 (215w) | 2/2 (164w) | **skill** |
| `policy-due-diligence` | 3/3 (590w) | 3/3 (680w) | tie |
| `simple-control` | 2/2 (9w) | 2/2 (10w) | tie |
| `vendor-comparison` | 3/3 (1,402w) | 3/3 (1,200w) | **skill** |

Key observations:
- **Zero pairwise losses (`5–0–2`):** Won every verification, synthesis, counter-evidence, and comparison case while keeping `simple-control` at 9 words and `missing-evidence` shorter than baseline (`60w` vs `67w`).

## Cross-skill trigger eval (2026-12-10)

Tested with all 7 `*-well` plugins mounted simultaneously on `gemini-4-neon-low` (`python3 tools/run_agy_eval.py --plugin plugins/research-well --triggers --all-plugins --model gemini-4-neon-low --workers 3`):

- **20/20 correct** (`TP=10, FN=0, FP=0, TN=10`)
- Zero false positives and zero cross-skill collisions across all 7 plugins.
