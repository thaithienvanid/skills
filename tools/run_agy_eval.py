"""A/B eval for any plugin in this repo, run live through the Antigravity CLI (`agy`).

Reads the same test cases as `claude plugin eval` and `tools/run_eval.py`
(plugins/<name>/evals/<case>/prompt.md, case.yaml, files/, graders/*.md).
For each case it runs two isolated temp workspaces:

  - skill: copies plugins/<name>/ (without evals/) into .agents/plugins/<name>/
  - base:  empty workspace with no plugin installed

Both arms still see your global agy config. Uninstall this repo's skills globally
before running: a case fails if its base arm loads one of them. Each row also
records which skills each arm loaded, since a skill that never loads can't help.

Because the prompt is sent untouched, this tests both automatic skill
triggering and skill quality in Antigravity, including real file edits and
diffs on coding cases. Grading uses `agy -p` in a clean directory with
position-swapped blind pairwise comparison.

Usage:
    python3 tools/run_agy_eval.py --plugin plugins/code-well
    python3 tools/run_agy_eval.py --plugin plugins/think-well --model gemini-4-neon-medium
    python3 tools/run_agy_eval.py --plugin plugins/write-well --triggers

Writes <plugin>/evals/results/agy-results.json (or agy-trigger-results.json)
(git-ignored) and prints a summary.
"""

import argparse
import concurrent.futures
import json
import random
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from grading import ask_until_valid, match_results, parse_verdict

ROOT = Path(__file__).resolve().parents[1]


def body(path):
    """Text after a leading '---' front-matter block."""
    text = path.read_text(encoding="utf-8")
    parts = text.split("---", 2)
    return parts[2].strip() if text.startswith("---") and len(parts) == 3 else text.strip()


def load_cases(plugin):
    cases = []
    for d in sorted((plugin / "evals").iterdir()):
        if not (d / "prompt.md").exists():
            continue
        expected = re.search(r"expected_outcome: \|\n((?:  .*\n?)+)", (d / "case.yaml").read_text(encoding="utf-8"))
        cases.append({
            "id": d.name,
            "dir": d,
            "prompt": body(d / "prompt.md"),
            "has_files": (d / "files").is_dir(),
            "expected": "\n".join(l[2:] for l in expected.group(1).splitlines()) if expected else "",
            "assertions": [body(g) for g in sorted((d / "graders").glob("*.md"))],
        })
    return cases


def activated_skills(stream):
    """Names of the skills whose SKILL.md shows up in a stream-json transcript."""
    return list(dict.fromkeys(re.findall(r"/skills/([a-z0-9-]+)/SKILL\.md", stream)))


def final_response(stream):
    """Final reply from the terminal `result` event of a stream-json transcript."""
    result = None
    for line in stream.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(event, dict) and event.get("event") == "result":
            result = event
    if result is None:
        raise RuntimeError("agy stream-json output has no `result` event; its format may have changed")
    if result.get("status") != "SUCCESS" or not result.get("response"):
        raise RuntimeError(f"agy run ended with status {result.get('status')}: {result.get('error') or 'empty response'}")
    return result["response"].strip()


def run_agy(prompt, cwd, model, timeout=180, output="text", disable_skills=False, retries=1):
    """Run one headless prompt; return (stdout, seconds). Retries timeouts only."""
    cmd = ["agy", "--model", model, "--dangerously-skip-permissions", "--output-format", output]
    if disable_skills:
        cmd.append("--disable-slash-commands")
    cmd.extend(["-p", prompt.replace("\x00", "")])
    last_err = None
    for attempt in range(retries + 1):
        t0 = time.monotonic()
        try:
            r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired as e:
            last_err = e
            if attempt < retries:
                continue
            raise
        elapsed = round(time.monotonic() - t0, 1)
        if r.returncode != 0:
            raise RuntimeError(f"agy exited {r.returncode}: {(r.stderr or r.stdout).strip()[:400]}")
        return r.stdout.strip(), elapsed
    raise last_err


def capture_workspace_changes(ws, base):
    """Everything that changed since commit `base`, whether or not the agent staged or committed it."""
    diff = subprocess.run(
        ["git", "diff", base, "--", ".", ":!.agents", ":!*.pyc", ":!*__pycache__*", ":!*.pytest_cache*"],
        cwd=ws,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    untracked = subprocess.run(
        ["git", "ls-files", "--others", "--exclude-standard"], cwd=ws, capture_output=True, text=True
    ).stdout.splitlines()
    parts = []
    if diff:
        parts.append(f"Git diff:\n```diff\n{diff}\n```")
    for rel in sorted(untracked):
        parts_rel = Path(rel).parts
        if rel.startswith(".agents/") or "__pycache__" in parts_rel or ".pytest_cache" in parts_rel or rel.endswith(".pyc"):
            continue
        p = ws / rel
        if p.is_file():
            raw = p.read_bytes()
            if b"\x00" in raw:
                continue
            parts.append(f"New file `{rel}`:\n```\n{raw.decode('utf-8', errors='replace')}\n```")
    return "\n\n".join(parts)


def run_arm(plugin, case, with_skill, model, timeout):
    with tempfile.TemporaryDirectory(prefix=f"agy-eval-{case['id']}-") as tmp:
        ws = Path(tmp)
        subprocess.run(["git", "init", "-q"], cwd=ws, check=True)
        subprocess.run(["git", "config", "user.email", "eval@example.com"], cwd=ws, check=True)
        subprocess.run(["git", "config", "user.name", "Eval"], cwd=ws, check=True)

        if case["has_files"]:
            shutil.copytree(
                case["dir"] / "files",
                ws,
                dirs_exist_ok=True,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"),
            )
            subprocess.run(["git", "add", "-A"], cwd=ws, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=ws, check=True)
            base = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ws, check=True, capture_output=True, text=True).stdout.strip()

        if with_skill:
            shutil.copytree(
                plugin,
                ws / ".agents" / "plugins" / plugin.name,
                ignore=shutil.ignore_patterns("evals"),
            )

        stream, elapsed = run_agy(case["prompt"], ws, model, timeout=timeout, output="stream-json")
        reply, skills = final_response(stream), activated_skills(stream)
        leaked = [] if with_skill else sorted(set(skills) & {p.name for p in (ROOT / "plugins").iterdir()})
        if leaked:
            raise RuntimeError(f"base arm loaded {', '.join(leaked)}; uninstall it from your global agy config first")
        changes = capture_workspace_changes(ws, base) if case["has_files"] else ""
        full = f"{reply}\n\n{changes}".strip() if changes else reply
        return {"text": reply, "changes": changes, "full": full, "seconds": elapsed, "words": len(reply.split()), "skills": skills}


def ask_grader(prompt, grader_model):
    with tempfile.TemporaryDirectory(prefix="agy-grade-") as tmp:
        subprocess.run(["git", "init", "-q"], cwd=tmp, check=True)
        return run_agy(prompt, Path(tmp), grader_model, timeout=180, disable_skills=True)[0]


def grade_assertions(case, attempt, grader_model):
    prompt = (
        "Grade an assistant's attempt against each statement. A statement passes only if "
        "the attempt clearly satisfies it.\n\n"
        f"Request:\n{case['prompt']}\n\nAttempt:\n{attempt}\n\nStatements:\n"
        + "\n".join(f"{i}. {a}" for i, a in enumerate(case["assertions"], 1))
        + '\n\nReply with JSON only (no markdown fences): '
        '{"results": [{"n": 1, "passed": true, "evidence": "short quote or reason"}, ...]}'
    )
    return ask_until_valid(lambda: ask_grader(prompt, grader_model), lambda out: match_results(case["assertions"], out))


def compare_once(case, first, second, grader_model):
    prompt = (
        "Two attempts at the same request. Judge which better serves the person: "
        "correct, minimal/in-scope, useful, honest about assumptions/verification, "
        "and an appropriate length.\n\n"
        f"Request:\n{case['prompt']}\n\nWhat a good attempt does:\n{case['expected']}\n\n"
        f"Attempt A:\n{first}\n\nAttempt B:\n{second}\n\n"
        'Reply with JSON only (no markdown fences): {"winner": "A" | "B" | "tie", "reason": "one sentence"}'
    )
    return ask_until_valid(lambda: ask_grader(prompt, grader_model), parse_verdict)


def compare(case, skill_full, base_full, grader_model):
    v1 = compare_once(case, skill_full, base_full, grader_model)
    v2 = compare_once(case, base_full, skill_full, grader_model)
    w1 = {"A": "skill", "B": "base"}.get(v1.get("winner"), "tie")
    w2 = {"A": "base", "B": "skill"}.get(v2.get("winner"), "tie")
    return (w1 if w1 == w2 else "tie"), [v1.get("reason", ""), v2.get("reason", "")]


def eval_case(plugin, case, run_idx, args):
    arms = [("skill", True), ("base", False)]
    random.Random(f"{args.seed}:{run_idx}:{case['id']}").shuffle(arms)
    ans = {name: run_arm(plugin, case, flag, args.model, args.timeout) for name, flag in arms}
    checks = {k: grade_assertions(case, ans[k]["full"], args.grader) for k in ("skill", "base")}
    winner, reasons = compare(case, ans["skill"]["full"], ans["base"]["full"], args.grader)
    row = {"id": case["id"], "run": run_idx, "winner": winner, "reasons": reasons}
    for k in ("skill", "base"):
        passed = sum(c["passed"] for c in checks[k])
        total = len(checks[k])
        row[k] = {
            "passed": passed,
            "total": total,
            "pass_rate": passed / max(total, 1),
            "checks": checks[k],
            "seconds": ans[k]["seconds"],
            "words": ans[k]["words"],
            "skills": ans[k]["skills"],
            "answer": ans[k]["text"],
            "changes": ans[k]["changes"],
        }
    return row


def eval_triggers(plugin, args):
    trig_path = plugin / "evals" / "trigger-eval.json"
    if not trig_path.is_file():
        raise SystemExit(f"No trigger-eval.json found at {trig_path}")
    items = json.loads(trig_path.read_text(encoding="utf-8"))
    if args.limit:
        # Keep balanced positive + negative slice when limiting
        pos = [x for x in items if x["should_trigger"]][: args.limit // 2]
        neg = [x for x in items if not x["should_trigger"]][: args.limit - len(pos)]
        items = pos + neg

    plugins_to_mount = [p for p in sorted((ROOT / "plugins").iterdir()) if p.is_dir()] if args.all_plugins else [plugin]

    def run_one(idx, item):
        with tempfile.TemporaryDirectory(prefix=f"agy-trig-{plugin.name}-") as tmp:
            ws = Path(tmp)
            subprocess.run(["git", "init", "-q"], cwd=ws, check=True)
            for pl in plugins_to_mount:
                shutil.copytree(pl, ws / ".agents" / "plugins" / pl.name, ignore=shutil.ignore_patterns("evals"))
            stream, elapsed = run_agy(item["query"], ws, args.model, timeout=args.timeout, output="stream-json")
            activated = activated_skills(stream)
        fired = plugin.name in activated
        others = [s for s in activated if s != plugin.name]
        ok = fired == bool(item["should_trigger"])
        return {
            "index": idx,
            "query": item["query"],
            "should_trigger": bool(item["should_trigger"]),
            "triggered": fired,
            "ok": ok,
            "other_skills": others,
            "seconds": elapsed,
        }

    rows = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = [pool.submit(run_one, i, item) for i, item in enumerate(items)]
        for fut in concurrent.futures.as_completed(futs):
            row = fut.result()
            rows.append(row)
            mark = "OK  " if row["ok"] else "MISS"
            other_note = f" others={row['other_skills']}" if row["other_skills"] else ""
            print(
                f"[{mark}] want={str(row['should_trigger']):<5} got={str(row['triggered']):<5} "
                f"({row['seconds']}s){other_note}  {row['query'][:70]}",
                flush=True,
            )

    rows.sort(key=lambda r: r["index"])
    tp = sum(r["should_trigger"] and r["triggered"] for r in rows)
    fn = sum(r["should_trigger"] and not r["triggered"] for r in rows)
    fp = sum(not r["should_trigger"] and r["triggered"] for r in rows)
    tn = sum(not r["should_trigger"] and not r["triggered"] for r in rows)
    out_dir = plugin / "evals" / "results"
    out_dir.mkdir(exist_ok=True)
    out_path = out_dir / "agy-trigger-results.json"
    out_path.write_text(json.dumps({"model": args.model, "all_plugins": args.all_plugins, "rows": rows}, indent=2), encoding="utf-8")
    print(f"\nTrigger eval ({plugin.name}, model={args.model}): {tp + tn}/{len(rows)} correct (TP={tp} FN={fn} FP={fp} TN={tn})")
    print(f"Saved: {out_path}")
    return {"plugin": plugin.name, "correct": tp + tn, "total": len(rows), "tp": tp, "fn": fn, "fp": fp, "tn": tn}


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--plugin", default=None, help="plugin folder, e.g. plugins/code-well")
    p.add_argument("--model", default="gemini-4-neon-medium", help="agy model under test")
    p.add_argument("--grader", default="gemini-4-neon-low", help="agy model for blind grading")
    p.add_argument("--runs", type=int, default=1)
    p.add_argument("--case", default=None, help="comma-separated case ids to run")
    p.add_argument("--triggers", action="store_true", help="run evals/trigger-eval.json instead of A/B content evals")
    p.add_argument("--all-plugins", action="store_true", help="mount all repo plugins during --triggers to test cross-skill collisions")
    p.add_argument("--all-triggers", action="store_true", help="run trigger-eval.json across every plugin with all plugins mounted")
    p.add_argument("--limit", type=int, default=0, help="optional balanced cap on --triggers queries")
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--timeout", type=int, default=180)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--resume", action="store_true", help="reuse completed rows from existing agy-results.json")
    args = p.parse_args()

    if args.all_triggers:
        args.all_plugins = True
        plugins = [pl for pl in sorted((ROOT / "plugins").iterdir()) if pl.is_dir() and not pl.name.startswith(".")]
        summaries = [eval_triggers(pl, args) for pl in plugins]
        total_ok = sum(s["correct"] for s in summaries)
        total_n = sum(s["total"] for s in summaries)
        print(f"\n=== Full-Box Trigger Matrix (model={args.model}): {total_ok}/{total_n} correct ===")
        for s in summaries:
            print(f"  {s['plugin']:<16} {s['correct']:>2}/{s['total']:<2} (TP={s['tp']} FN={s['fn']} FP={s['fp']} TN={s['tn']})")
        return

    if not args.plugin:
        p.error("--plugin is required unless --all-triggers is set")

    plugin = (ROOT / args.plugin).resolve()
    if args.triggers:
        eval_triggers(plugin, args)
        return
    only_cases = {c.strip() for c in args.case.split(",") if c.strip()} if args.case else None
    cases = [c for c in load_cases(plugin) if not only_cases or c["id"] in only_cases]
    if not cases:
        raise SystemExit("No matching cases found.")

    out_dir = plugin / "evals" / "results"
    out_dir.mkdir(exist_ok=True)
    out_path = out_dir / "agy-results.json"

    rows = []
    done_keys = set()
    if args.resume and out_path.is_file():
        prev = json.loads(out_path.read_text(encoding="utf-8"))
        for r in prev.get("rows", []):
            if not only_cases or r["id"] in only_cases:
                rows.append(r)
                done_keys.add((r["id"], r["run"]))

    order = {c["id"]: i for i, c in enumerate(cases)}

    def save_checkpoint():
        rows.sort(key=lambda r: (order.get(r["id"], 999), r["run"]))
        out_path.write_text(json.dumps({"model": args.model, "grader": args.grader, "rows": rows}, indent=2), encoding="utf-8")

    failed = []
    jobs = [(c, r) for c in cases for r in range(args.runs) if (c["id"], r) not in done_keys]
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = {pool.submit(eval_case, plugin, c, r, args): (c["id"], r) for c, r in jobs}
        for fut in concurrent.futures.as_completed(futs):
            try:
                row = fut.result()
            except Exception as e:  # keep the other cases; --resume retries this one
                failed.append(futs[fut])
                print(f"{futs[fut][0]:<20} run {futs[fut][1]}: FAILED: {e}", flush=True)
                continue
            rows.append(row)
            save_checkpoint()
            print(
                f"{row['id']:<20} run {row['run']}: "
                f"checks skill/base={row['skill']['passed']}/{row['skill']['total']} vs "
                f"{row['base']['passed']}/{row['base']['total']}  "
                f"winner={row['winner']:<5} loaded={plugin.name in row['skill']['skills']} words={row['skill']['words']}/{row['base']['words']} "
                f"time={row['skill']['seconds']}s/{row['base']['seconds']}s",
                flush=True,
            )

    save_checkpoint()

    s_pass = sum(r["skill"]["passed"] for r in rows)
    b_pass = sum(r["base"]["passed"] for r in rows)
    total = sum(r["skill"]["total"] for r in rows)
    wins = {k: sum(r["winner"] == k for r in rows) for k in ("skill", "base", "tie")}
    s_words = sum(r["skill"]["words"] for r in rows)
    b_words = sum(r["base"]["words"] for r in rows)
    print(f"\nModel: {args.model} (grader: {args.grader})")
    print(f"Checks passed: skill {s_pass}/{total} vs base {b_pass}/{total}")
    print(f"Pairwise (both orders): {wins}")
    print(f"Total words: skill {s_words} vs base {b_words}")
    print(f"Skill loaded: {sum(plugin.name in r['skill'].get('skills', []) for r in rows)}/{len(rows)} skill-arm runs")
    print(f"Saved: {out_path}")
    if failed:
        raise SystemExit(f"{len(failed)} run(s) failed and are not in these totals; rerun with --resume: {failed}")


if __name__ == "__main__":
    main()
