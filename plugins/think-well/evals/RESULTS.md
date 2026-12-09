# think-well: eval results

## Live A/B eval: think-well vs. no skill (2026-12-10)

Model under test: `gemini-4-neon-medium` via `agy` (blind position-swapped grader: `gemini-4-neon-low`). The skill arm mounted `plugins/think-well/` in `.agents/plugins/think-well/` and sent `prompt.md` untouched, testing both automatic skill triggering and content (`python3 tools/run_agy_eval.py --plugin plugins/think-well --workers 3 --timeout 240`).

11 cases across business, personal finance, workplace judgment, conflicting sources, math, creative writing, and a trivial control.

| | **think-well** | No skill |
|---|---|---|
| Checks passed | **36/37** | 33/37 |
| Pairwise (both orders) | **5 wins / 1 loss / 5 ties** | — |
| Total words across all answers | 3,521 | 3,459 |

| Case | think-well | No skill | Pairwise |
|---|---|---|---|
| `conflicting-sources` | **3/3** (190w) | 2/3 (238w) | **skill** |
| `coworker-cc` | **3/3** (309w) | 1/3 (283w) | **skill** |
| `creative-naming` | 2/2 (328w) | 2/2 (315w) | **skill** |
| `false-premise-churn` | 3/4 (367w) | 3/4 (340w) | tie |
| `landlord-email` | 2/2 (69w) | 2/2 (74w) | tie |
| `loan-vs-invest` | 4/4 (486w) | 4/4 (429w) | **skill** |
| `meditation-study` | 4/4 (328w) | 4/4 (345w) | tie |
| `plan-risk` | 6/6 (845w) | 6/6 (841w) | tie |
| `simple-control` | 2/2 (6w) | 2/2 (1w) | tie |
| `twin-primes` | 3/3 (243w) | 3/3 (244w) | **skill** |
| `webinar-timezones` | 4/4 (350w) | 4/4 (349w) | base |

Key observations:
- **Stronger judgment & source grounding:** Won pairwise **5–1** across conflicting sources (`3/3` vs `2/3`), workplace conflict (`3/3` vs `1/3`), financial trade-offs, math rigor, and creative naming.
- **No overhead on light asks:** `simple-control` stayed 6 words and `landlord-email` stayed 69 words.

## Cross-skill trigger eval (2026-12-10)

Tested with all 7 `*-well` plugins mounted simultaneously on `gemini-4-neon-low` (`python3 tools/run_agy_eval.py --plugin plugins/think-well --triggers --all-plugins --model gemini-4-neon-low --workers 3`):

- **20/20 correct** (`TP=10, FN=0, FP=0, TN=10`)
- Zero false positives and zero cross-skill collisions across all 7 plugins.
