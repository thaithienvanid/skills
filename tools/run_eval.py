"""A/B eval for any plugin's skill in this repo, run against the Claude API.

Reads the same test cases as `claude plugin eval`
(plugins/<name>/evals/<case>/prompt.md, case.yaml, graders/*.md), so there is
one source of truth. For each case it answers the prompt with and without the
skill, then:

  1. checks every grader assertion against each answer (pass/fail), and
  2. runs a blind pairwise comparison, twice with the order swapped, to cancel
     position bias; if the two verdicts disagree it counts as a tie.

Usage:
    pip install anthropic
    export ANTHROPIC_API_KEY=...
    python tools/run_eval.py --plugin plugins/think-well --runs 3

Writes <plugin>/evals/results/api-results.json (git-ignored) and prints a summary.

Notes:
- The skill is given as a system prompt, so this measures the skill's content,
  not whether Claude would choose to load it. `claude plugin eval` tests both.
- Output token counts include thinking tokens.
- Cases with input files (files/) get the files pasted into the prompt, since
  an API call can't edit a working copy. Use `claude plugin eval` to test real edits.
"""

import argparse
import json
import random
import re
from pathlib import Path

import anthropic

ROOT = Path(__file__).resolve().parents[1]


def body(path):
    """Text after a leading '---' front-matter block."""
    text = path.read_text()
    parts = text.split("---", 2)
    return parts[2].strip() if text.startswith("---") and len(parts) == 3 else text.strip()


def with_files(case_dir, prompt):
    files = case_dir / "files"
    if not files.is_dir():
        return prompt
    parts = [prompt, "", "Here are the files:"]
    for f in sorted(p for p in files.rglob("*") if p.is_file()):
        parts.append(f"\n--- {f.relative_to(files).as_posix()} ---\n{f.read_text()}")
    return "\n".join(parts)


def load_cases(plugin):
    cases = []
    for d in sorted((plugin / "evals").iterdir()):
        if not (d / "prompt.md").exists():
            continue
        expected = re.search(r"expected_outcome: \|\n((?:  .*\n?)+)", (d / "case.yaml").read_text())
        cases.append({
            "id": d.name,
            "prompt": with_files(d, body(d / "prompt.md")),
            "expected": "\n".join(l[2:] for l in expected.group(1).splitlines()) if expected else "",
            "assertions": [body(g) for g in sorted((d / "graders").glob("*.md"))],
        })
    return cases


def parse_json(text):
    """First JSON object in a reply (tolerates prose or code fences around it)."""
    start = text.find("{")
    if start < 0:
        raise ValueError(f"no JSON in grader reply: {text[:200]!r}")
    obj, _ = json.JSONDecoder().raw_decode(text[start:])
    return obj


class Runner:
    def __init__(self, args):
        # Default SDK retries handle 429/5xx; raise them a little for long batches.
        self.client = anthropic.Anthropic(max_retries=4)
        self.args = args

    def ask(self, model, prompt, system=None, effort=None, max_tokens=16000):
        kwargs = {"model": model, "max_tokens": max_tokens,
                  "messages": [{"role": "user", "content": prompt}]}
        if system:
            kwargs["system"] = system
        if effort:
            # Effort is the reasoning-depth control on current models; on Opus 5.5
            # thinking is always on and cannot be disabled.
            kwargs["output_config"] = {"effort": effort}
        msg = self.client.messages.create(**kwargs)
        text = "".join(b.text for b in msg.content if b.type == "text")
        return {"text": text, "output_tokens": msg.usage.output_tokens,
                "truncated": msg.stop_reason == "max_tokens"}

    def check_assertions(self, case, answer):
        prompt = (
            "Grade an answer against each statement. A statement passes only if the "
            "answer clearly satisfies it.\n\n"
            f"Request:\n{case['prompt']}\n\nAnswer:\n{answer}\n\nStatements:\n"
            + "\n".join(f"{i}. {a}" for i, a in enumerate(case["assertions"], 1))
            + '\n\nReply with JSON only: {"results": [{"n": 1, "passed": true, "evidence": "short quote or reason"}, ...]}'
        )
        r = self.ask(self.args.grader, prompt, effort=self.args.grader_effort, max_tokens=8000)
        results = parse_json(r["text"])["results"]
        return [{"text": a, "passed": bool(x["passed"]), "evidence": x.get("evidence", "")}
                for a, x in zip(case["assertions"], results)]

    def compare_once(self, case, first, second):
        prompt = (
            "Two answers to the same request. Judge which better serves the person: "
            "correct, useful, honest about assumptions and uncertainty, and an "
            "appropriate length.\n\n"
            f"Request:\n{case['prompt']}\n\nWhat a good answer does:\n{case['expected']}\n\n"
            f"Answer A:\n{first}\n\nAnswer B:\n{second}\n\n"
            'Reply with JSON only: {"winner": "A" | "B" | "tie", "reason": "one sentence"}'
        )
        r = self.ask(self.args.grader, prompt, effort=self.args.grader_effort, max_tokens=8000)
        return parse_json(r["text"])

    def compare(self, case, skill_ans, base_ans):
        """Blind comparison in both orders; disagreement counts as a tie."""
        v1 = self.compare_once(case, skill_ans, base_ans)   # skill is A
        v2 = self.compare_once(case, base_ans, skill_ans)   # skill is B
        w1 = {"A": "skill", "B": "base"}.get(v1["winner"], "tie")
        w2 = {"A": "base", "B": "skill"}.get(v2["winner"], "tie")
        return (w1 if w1 == w2 else "tie"), [v1.get("reason", ""), v2.get("reason", "")]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="claude-opus-5-5")
    p.add_argument("--effort", default=None, help="low|medium|high|xhigh|max (model default if unset)")
    p.add_argument("--grader", default="claude-opus-5-5")
    p.add_argument("--grader-effort", default="low")
    p.add_argument("--runs", type=int, default=3)
    p.add_argument("--case", default=None, help="run only this case id")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--plugin", required=True, help="plugin folder, e.g. plugins/think-well")
    p.add_argument("--skill", default=None,
                   help="SKILL.md to test (e.g. a variant), default: the plugin's skill")
    args = p.parse_args()
    random.seed(args.seed)
    plugin = (ROOT / args.plugin).resolve()
    skill_path = Path(args.skill) if args.skill else next(plugin.glob("skills/*/SKILL.md"))
    skill_text = skill_path.read_text()
    out_dir = plugin / "evals" / "results"

    runner = Runner(args)
    cases = [c for c in load_cases(plugin) if not args.case or c["id"] == args.case]
    rows = []
    for case in cases:
        for run in range(args.runs):
            # Randomise which arm runs first so time-of-call effects don't favour one.
            arms = [("skill", skill_text), ("base", None)]
            random.shuffle(arms)
            ans = {name: runner.ask(args.model, case["prompt"], system, args.effort) for name, system in arms}
            checks = {k: runner.check_assertions(case, ans[k]["text"]) for k in ans}
            winner, reasons = runner.compare(case, ans["skill"]["text"], ans["base"]["text"])
            row = {"id": case["id"], "run": run, "winner": winner, "reasons": reasons}
            for k in ("skill", "base"):
                passed = sum(c["passed"] for c in checks[k])
                row[k] = {"pass_rate": passed / max(len(checks[k]), 1), "checks": checks[k],
                          "output_tokens": ans[k]["output_tokens"],
                          "truncated": ans[k]["truncated"], "answer": ans[k]["text"]}
            rows.append(row)
            flag = " (TRUNCATED)" if row["skill"]["truncated"] or row["base"]["truncated"] else ""
            print(f"{case['id']:<20} run {run}: pass skill/base="
                  f"{row['skill']['pass_rate']:.0%}/{row['base']['pass_rate']:.0%}  "
                  f"winner={winner:<5} tokens={row['skill']['output_tokens']}/{row['base']['output_tokens']}{flag}")

    out_dir.mkdir(exist_ok=True)
    (out_dir / "api-results.json").write_text(json.dumps(rows, indent=2))
    n = max(len(rows), 1)
    wins = {k: sum(r["winner"] == k for r in rows) for k in ("skill", "base", "tie")}
    pr = {k: sum(r[k]["pass_rate"] for r in rows) / n for k in ("skill", "base")}
    tok = {k: sum(r[k]["output_tokens"] for r in rows) for k in ("skill", "base")}
    print(f"\nAssertion pass rate  skill {pr['skill']:.0%}  base {pr['base']:.0%}")
    print(f"Pairwise (both orders) {wins}")
    print(f"Output tokens  skill {tok['skill']}  base {tok['base']}  "
          f"({(tok['skill'] / max(tok['base'], 1) - 1) * 100:+.0f}%)")


if __name__ == "__main__":
    main()
