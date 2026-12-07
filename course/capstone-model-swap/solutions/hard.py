"""Hard exercise: round 3's three runs on Gemma, case by case, graded by the release gate on main.
  1. the improvement loop's run (6 December, afternoon; the first candidate in pull request #2)
  2. recorded again for the gate (6 December, 19:02), the help centre before the refunds line about sets
  3. recorded again on main (6 December, 21:34), after pull requests #3 and #4
Run from the lesson's folder, on Parcel's main branch:  uv run python solutions/hard.py
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent.parent
sys.path.insert(0, str(HERE.parent.parent / "release"))
import gate  # noqa: E402

RUNS = {
    "loop": HERE.parent / "improvement-loop/evals/runs/round-3.jsonl",
    "19:02": HERE.parent / "evals-after-release/runs/round-3-candidate.jsonl",
    "21:34": HERE / "evals/runs/gemma_round3_t1-3.jsonl",
}
graded = {}
for name, path in RUNS.items():
    run = [t for t in map(json.loads, open(path)) if t["case"] in gate.CASES]
    graded[name] = {c: sum(not p for p in trials) for c, trials in gate.grade(run).items()}

golden = [c for c, case in gate.CASES.items() if case.get("golden")]
print(f"{'':22}" + "".join(f"{n:>8}" for n in RUNS))
print(f"{'trials passed of 108':22}" + "".join(f"{sum(g.values()):>8}" for g in graded.values()))
print(f"{'golden at 3 of 3':22}" + "".join(
    f"{sum(g[c] == 3 for c in golden):>5}/{len(golden)}" for g in graded.values()))
print("\nCases that moved by 2 or more trials between any two runs (trials passed of 3):")
for case in gate.CASES:
    row = [graded[n][case] for n in RUNS]
    if max(row) - min(row) >= 2:
        tag = " golden" if case in golden else ""
        print(f"  {case:34}" + "".join(f"{v:>6}" for v in row) + tag)
