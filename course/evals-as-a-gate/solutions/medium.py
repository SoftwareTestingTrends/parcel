"""Medium: a rule for capability cases. A capability case that passed at least 2 of 3 baseline trials
mustn't drop to 0 of 3. Run from the repository's root, with the release gate in release/:
    uv run python course/evals-as-a-gate/solutions/medium.py RUN.jsonl
No model calls."""

import sys
from pathlib import Path

sys.path.insert(0, "release")
import gate  # noqa: E402

base = gate.grade(gate.load("release/past/baseline-v2-2026-11-22.jsonl"))
cand = gate.grade(gate.load(sys.argv[1]))
print(f"candidate: {Path(sys.argv[1]).name}")
fired = 0
for case_id, trials in cand.items():
    if gate.CASES[case_id]["type"] != "capability" or gate.CASES[case_id].get("golden"):
        continue
    before = base[case_id]
    passed_before = len(before) - gate.failed(before)
    passed_now = len(trials) - gate.failed(trials)
    if passed_before >= 2 and passed_now == 0:
        fired += 1
        first = next(p[0] for p in trials if p)
        print(f"  FIRES {case_id}: {passed_before} of 3 in the baseline, 0 of 3 now ({first})")
print(f"  {fired} capability case(s) dropped to 0 of 3")
