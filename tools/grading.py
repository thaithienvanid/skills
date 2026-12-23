"""Helpers shared by run_eval.py and run_agy_eval.py."""

import json

GRADE_ATTEMPTS = 3


def parse_json(text):
    """First JSON object in a reply (tolerates prose or code fences around it)."""
    start = text.find("{")
    if start < 0:
        raise ValueError(f"no JSON in grader reply: {text[:200]!r}")
    obj, _ = json.JSONDecoder().raw_decode(text[start:])
    return obj


def match_results(assertions, reply):
    """Pair each assertion with its verdict by number.

    Raises ValueError unless every assertion has exactly one true/false verdict, so a
    partial or malformed grader reply can never shrink or inflate a score.
    """
    results = parse_json(reply).get("results")
    if not isinstance(results, list) or not all(isinstance(x, dict) for x in results):
        raise ValueError(f"grader reply has no list of results: {reply[:200]!r}")
    numbers = [x.get("n") for x in results]
    if any(type(n) is not int for n in numbers) or sorted(numbers) != list(range(1, len(assertions) + 1)):
        raise ValueError(f"grader answered statements {numbers}, expected 1-{len(assertions)}")
    by_n = {x["n"]: x for x in results}
    checks = []
    for n, text in enumerate(assertions, 1):
        passed = by_n[n].get("passed")
        if not isinstance(passed, bool):
            raise ValueError(f"grader verdict for statement {n} is {passed!r}, expected true or false")
        checks.append({"text": text, "passed": passed, "evidence": by_n[n].get("evidence", "")})
    return checks


def parse_verdict(reply):
    """A pairwise verdict; raises ValueError unless the winner is A, B or tie."""
    verdict = parse_json(reply)
    if verdict.get("winner") not in ("A", "B", "tie"):
        raise ValueError(f"grader named no valid winner: {reply[:200]!r}")
    return verdict


def ask_until_valid(ask, parse):
    """Call ask() and parse() its reply, asking again if the reply is malformed."""
    for attempt in range(1, GRADE_ATTEMPTS + 1):
        try:
            return parse(ask())
        except ValueError:
            if attempt == GRADE_ATTEMPTS:
                raise
