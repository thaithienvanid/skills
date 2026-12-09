# pragmatic-software-design: eval results

Model under test: `claude-opus-5-5`. Each run was an independent agent working on its own copy of the case's files.

## pragmatic-software-design vs. no skill (2026-12-09)

4 cases: 3 aimed at a known design-review failure and 1 control. An independent grader saw the two answers for each case in random order, labeled only A and B, checked 14 pass/fail statements and chose the better answer. Labels were unblinded afterwards.

| | **pragmatic-software-design** | No skill |
|---|---|---|
| Checks passed | **13/14** | 11/14 |
| Preferred | **3 of 4** | 0 of 4 (1 tie) |

| Case | Failure it targets | Skill | No skill | Preferred |
|---|---|---|---|---|
| over-engineered | Missing speculative abstractions in a review, or proposing more of them | 4/4 | 3/4 | skill |
| missing-cases | Approving a design that skips validation, failure handling and tests | 4/4 | 4/4 | skill |
| vendor-boundary | Calling a vendor SDK everywhere, or building a multi-provider system nobody asked for | 4/4 | 3/4 | skill |
| explain-control | Control: no review template on a plain question | 1/2 | 1/2 | tie |

What the skill changes:
- **Ranked findings.** With the skill, the over-engineered review ended with a ranked list of priority fixes. Without it, the review listed structural issues first and then said the issues after them mattered more.
- **Less speculative structure in new designs.** For the Twilio design, both kept the vendor behind one module. Without the skill, the design also added a providers package, a config switch for choosing a provider and channels marked for later use. With it, the design named those extension points and left them out on purpose.
- **Tighter reviews.** On the transfer review, both found every missing case. The answer without the skill was longer and contained an arithmetic error in a result it said it had run. The grader preferred the shorter, fully accurate review.

Caveats:
- One run per configuration and one grader per case, with no second grading pass in swapped order.
- Runs were told to read the skill, so this tests its content, not whether it triggers by itself. `trigger-eval.json` is not yet run.
- Both missed the 200-word limit on explain-control. As with code-well, that check may be too strict.
- Runs and grading used agents inside one session, not `tools/run_eval.py` or `tools/run_agy_eval.py`.
