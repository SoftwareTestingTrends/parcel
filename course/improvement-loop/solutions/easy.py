"""Lesson: The improvement loop. The easy exercise: which cases change when nothing changed?
Compares the unchanged rerun (trials 4-6) with the baseline, then lists the cases that also changed in round 1.
  uv run python solutions/easy.py
No model calls.
"""
from pathlib import Path

from parcel.web.report import grade_run

EVALS = Path(__file__).parent.parent / "evals"
baseline = grade_run(EVALS, EVALS / "runs/baseline-v2.jsonl")
rerun = grade_run(EVALS, EVALS / "runs/trials-4-to-6.jsonl")
round_1 = grade_run(EVALS, EVALS / "runs/round-1.jsonl")


def changes(after):
    """{case: change in trials passed} for every case that moved."""
    return {c: after[c].passed - b.passed for c, b in baseline.items() if after[c].passed != b.passed}


def rate(results):
    trials = [t for r in results.values() for t in r.trials]
    return 100 * sum(t.passed for t in trials) / len(trials)


nothing = changes(rerun)
print(f"unchanged rerun: {rate(rerun):.1f}% against {rate(baseline):.1f}%, "
      f"{rate(rerun) - rate(baseline):+.1f} points")
print(f"{len(nothing)} of {len(baseline)} cases changed: "
      f"{sum(v > 0 for v in nothing.values())} up, {sum(v < 0 for v in nothing.values())} down")
for case, change in sorted(nothing.items(), key=lambda kv: kv[1]):
    print(f"  {case:34} {change:+d}")

r1 = changes(round_1)
print(f"\nround 1: {len(r1)} cases changed; these also changed with nothing changed:")
for case in sorted(r1):
    if case in nothing:
        print(f"  {case:34} round 1 {r1[case]:+d}, unchanged rerun {nothing[case]:+d}")
print("only in round 1:", ", ".join(f"{c} {r1[c]:+d}" for c in sorted(r1) if c not in nothing))
