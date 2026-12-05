# think-well: eval results

Model under test: `claude-opus-5-5`. Each run was an independent agent that answered the prompt as it would in a chat.

## think-well vs. no skill (2026-12-05)

11 cases across business, personal finance, workplace, research claims, maths, creative and a trivial control. An independent grader saw the answers for each case in random order, checked 37 pass/fail statements, and ranked the answers. Labels were unblinded afterwards.

| | **think-well** | No skill |
|---|---|---|
| Checks passed | **37/37** | 32/37 |
| Ranked higher | **8 of 11** | 2 of 11 (1 tie) |
| Total words across all answers | 5,099 | 5,123 |

| Case | think-well | No skill | Ranked higher |
|---|---|---|---|
| false-premise-churn | 4/4 | 3/4 | think-well |
| landlord-email | 2/2 | 2/2 | think-well |
| webinar-timezones | 4/4 | 3/4 | think-well |
| twin-primes | 3/3 | 3/3 | think-well |
| coworker-cc | 3/3 | 3/3 | no skill |
| loan-vs-invest | 4/4 | 3/4 | think-well |
| meditation-study | 4/4 | 3/4 | think-well |
| plan-risk | 6/6 | 5/6 | think-well |
| conflicting-sources | 3/3 | 3/3 | think-well |
| creative-naming | 2/2 | 2/2 | no skill |
| simple-control | 2/2 | 2/2 | tie |

What the skill changes:
- **Explicit assumptions and confidence.** All 5 checks the baseline missed were this one. Without the skill, answers hedged implicitly but rarely said what they assumed or how sure they were.
- **Better answers on judgment calls** (churn, loan, meditation, plan, webinar), where think-well ranked higher every time.
- **No harm on light tasks.** The trivial control stayed one line, and the creative answer stayed short. The two cases the baseline won came down to wording and tone (a warmer email draft, a different name list), not correctness.

Caveats:
- One run per configuration.
- The main check that separated the two tests a behaviour the skill asks for directly, so part of the gap is the skill doing what it says. The blind rankings capture overall quality beyond that.
- With-skill runs were told to read the skill, so this tests the content, not whether the skill triggers by itself. `trigger-eval.json` holds 20 prompts for testing that.
