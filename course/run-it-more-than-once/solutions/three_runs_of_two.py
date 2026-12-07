"""Lesson: Run it once, run it ten times. A solution to the easy exercise.

Splits each case's six trials into three runs of two, instead of two runs of three, and asks how far apart
the best and worst of the three runs are when nothing changed. No model calls.
Run from the run-it-more-than-once folder:  uv run python solutions/three_runs_of_two.py
"""
import json
import random
import sys
from pathlib import Path

EVALS = Path(__file__).parent.parent / "evals"
sys.path.insert(0, str(EVALS))
from graders import BY_EXPECT_KEY, EVERY_TRIAL  # noqa: E402

CASES = {c["id"]: c for c in json.loads((EVALS / "cases.json").read_text())}


def passed(t):
    """The same pass rule as consistency.py: every code grader and our hand label pass."""
    case = CASES[t["case"]]
    problems = [p for key, want in case["expect"].items() for p in BY_EXPECT_KEY[key](t, want)]
    problems += [p for grader in EVERY_TRIAL for p in grader(t)]
    return not problems


results_by_case = {}
for line in (EVALS / "runs/six_trials.jsonl").open():
    t = json.loads(line)
    results_by_case.setdefault(t["case"], [None] * 6)[t["trial"] - 1] = passed(t)

random.seed(13)
spreads = []
for _ in range(20_000):
    runs = [0, 0, 0]
    for results in results_by_case.values():      # six True/False per case
        order = random.sample(results, 6)
        for run in range(3):
            runs[run] += sum(order[2 * run: 2 * run + 2])
    rates = [r / (2 * len(results_by_case)) for r in runs]
    spreads.append(max(rates) - min(rates))
spreads.sort()
print(f"same Parcel, three runs of 2 trials: 95% of the time the best and worst are within "
      f"{100 * spreads[int(0.95 * len(spreads))]:.1f} points")
print(f"(5/6) ** 10 = {(5 / 6) ** 10:.2f}")
