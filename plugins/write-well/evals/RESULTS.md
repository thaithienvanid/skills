# write-well: eval results

Model under test: `claude-opus-5-5`. Each run was an independent agent that answered the prompt as it would in a chat. With-skill runs were told to read the skill, so these results test what the skill says, not whether it triggers by itself. `trigger-eval.json` holds 20 prompts for testing triggering, which hasn't been run yet.

## write-well vs. no skill (2026-12-06)

10 cases: a buried answer, a novice reader, an expert reader, a rewrite that must keep every condition, setup steps, an error message, a team email, a non-native English reader, and two controls (a one-line fact and a short poem). Two independent graders saw each pair of answers blind, with the order swapped between them. A check counts as passed only if both graders passed it. A case counts as a win only if both graders ranked the same answer higher; otherwise it's a tie.

| | **write-well** | No skill |
|---|---|---|
| Checks passed | **30/30** | 25/30 |
| Ranked higher | **8 of 10** | 0 of 10 (2 ties) |
| Total words across all answers | 2,453 | 3,034 |

| Case | write-well | No skill | Ranked higher |
|---|---|---|---|
| flight-cancelled | 3/3 | 1/3 | write-well |
| novice-cholesterol | 3/3 | 3/3 | write-well |
| expert-postgres | 3/3 | 3/3 | tie (graders split) |
| refund-rewrite | 3/3 | 2/3 | write-well |
| ssh-setup | 3/3 | 3/3 | tie |
| upload-error | 4/4 | 4/4 | write-well |
| release-email | 4/4 | 3/4 | write-well |
| deposit-non-native | 3/3 | 3/3 | write-well |
| simple-control | 2/2 | 1/2 | write-well |
| poem-control | 2/2 | 2/2 | write-well |

What the skill changes:
- **The answer comes first.** In the flight case, the answer with the skill opened with the compensation, refund and rebooking, and said in plain words what EU Regulation 261/2004 is. The answer without it opened with the legal basis and cited the regulation bare.
- **Nothing is added that the user didn't say.** Without the skill, the team email invented a code freeze and the refund rewrite settled an ambiguity in the policy on its own. With the skill, both answers kept to the facts given and raised open questions in a note.
- **Shorter answers that lose nothing.** Total length fell by 19%, with the biggest cuts on the error message (106 vs 210 words) and the cholesterol explanation (411 vs 585). Every with-skill answer passed every check.
- **No harm on the controls.** The fact question got a one-line answer, and the poem had nothing added around it.

Caveats:
- One run per configuration. `claude plugin eval` (3 runs per case) couldn't run where these results were produced, because Claude Code wasn't signed in there.
- The skill's author also wrote the checks, so they may favour what the skill asks for. The blind rankings measure overall quality beyond that.
- Graders were Claude agents, not people.

## Antigravity live A/B: write-well vs. no skill (2026-12-06)

Model under test: `gemini-4-neon-medium` via `agy` (blind position-swapped grader: `gemini-4-neon-low`). The skill arm mounted `plugins/write-well/` in `.agents/plugins/write-well/` and sent `prompt.md` untouched, testing both automatic skill triggering and content (`python3 tools/run_agy_eval.py --plugin plugins/write-well`).

| | **write-well** | No skill |
|---|---|---|
| Checks passed | **30/30** | 28/30 |
| Pairwise (both orders) | **6 of 10** | 2 of 10 (2 ties) |
| Total words across all answers | 2,326 | 2,154 |

- Won pairwise on `flight-cancelled` (3/3 vs 1/3), `novice-cholesterol`, `refund-rewrite`, `ssh-setup`, `upload-error`, and `poem-control`; tied on `simple-control` and `release-email`.
- Both baseline wins (`expert-postgres`, `deposit-non-native`) passed 3/3 on both arms and came down to a factual slip on Postgres cross-type indexing and a shorter baseline answer with Vietnamese translations rather than skill wording.
