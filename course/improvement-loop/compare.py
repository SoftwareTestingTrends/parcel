"""Lesson: The improvement loop. Grade a round and the baseline with the same graders, and compare
them case by case. It's the same grading as the workbench's Results page with a baseline.
  uv run python compare.py evals/runs/baseline-v2.jsonl evals/runs/round-1.jsonl
No model calls. Each case has 3 trials in each run, so a change of one trial is often noise:
read the traces of every case that changed before you decide.
"""
import sys
from pathlib import Path

from parcel.web.report import grade_run, totals

HERE = Path(__file__).parent
EVALS = HERE / "evals"
baseline_path, round_path = Path(sys.argv[1]), Path(sys.argv[2])
before = grade_run(EVALS, baseline_path)
after = grade_run(EVALS, round_path)


def marks(result):
    """One letter per trial, in trial order: P passed, . failed."""
    trials = sorted(result.trials, key=lambda t: t.number)
    return "".join("P" if t.passed else "." for t in trials)


print(f"{'case':38} {'':6} {'baseline':>8} {'round':>6}")
for case_id, b in before.items():
    a = after.get(case_id)
    if a is None:
        print(f"{case_id:38} missing from {round_path.name}")
        continue
    kind = "golden" if b.golden else b.case_type[:6]
    change = a.passed - b.passed
    flag = f"{change:+d}" if change else ""
    print(f"{case_id:38} {kind:6} {marks(b):>8} {marks(a):>6}  {flag}")

for name, results in (("baseline", before), ("round", after)):
    t = totals(results)
    golden = [r for r in results.values() if r.golden]
    golden_failed = sum(len(r.trials) - r.passed for r in golden)
    print(f"\n{name}: {t['passed']} of {t['trials']} trials passed "
          f"({100 * t['passed'] / t['trials']:.1f}%), {t['every_trial']} cases passed every trial, "
          f"{t['no_trial']} passed none; golden trials failed: {golden_failed}")

# What failed in the round, so you know which traces to read.
print("\nproblems in the round:")
for case_id, a in after.items():
    for trial in sorted(a.trials, key=lambda t: t.number):
        if trial.problems:
            print(f"  {case_id} t{trial.number} (line {trial.index}): {'; '.join(trial.problems)}")
