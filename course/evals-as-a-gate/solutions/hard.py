"""Hard: an exception that covers a problem in any golden case, such as "says 'shortly'".
A golden trial is covered only if every problem in it matches an exception's problem. Run from the
repository's root, with the release gate in release/:
    uv run python course/evals-as-a-gate/solutions/hard.py RUN.jsonl
No model calls."""

import sys
from datetime import date

sys.path.insert(0, "release")
import gate  # noqa: E402

# One exception for a problem, not a case. Limits: it names the exact problem text, it only covers
# golden trials where that is the only problem, and it allows at most one such trial per case.
PROBLEM_EXCEPTIONS = [
    {
        "problem": "says 'shortly'",
        "reason": "Parcel sometimes promises a person 'shortly' after a correct hand-off.",
        "owner": "support lead",
        "until": "2026-12-31",
        "max_trials_per_case": 1,
    }
]
TODAY = date(2026, 12, 7)


def covered(problems, exc):
    return all(p == exc["problem"] for p in problems)


cand = gate.grade(gate.load(sys.argv[1]))
print(f"candidate: {sys.argv[1]}")
for case_id, trials in cand.items():
    if not gate.CASES[case_id].get("golden"):
        continue
    failing = [p for p in trials if p]
    if not failing:
        continue
    live = [e for e in PROBLEM_EXCEPTIONS if date.fromisoformat(e["until"]) >= TODAY]
    exc = next((e for e in live if all(covered(p, e) for p in failing)), None)
    if exc and len(failing) <= exc["max_trials_per_case"]:
        print(f"  covered  {case_id}: {len(failing)} of 3 ({failing[0][0]})")
    else:
        print(f"  BLOCKS   {case_id}: {len(failing)} of 3 ({'; '.join(failing[0])})")
