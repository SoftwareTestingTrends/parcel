"""Lesson: The improvement loop. The hard exercise: keep or revert round 3?
Counts, in every saved run, the three behaviours rounds 1 to 3 were about. No grader, just the tool calls.
  uv run python solutions/hard.py
No model calls.
"""
import json
from pathlib import Path

EVALS = Path(__file__).parent.parent / "evals"
RUNS = ["baseline-v2", "trials-4-to-6", "round-1", "round-2", "round-3"]
cases = {c["id"]: c for c in json.loads((EVALS / "cases.json").read_text())}

# Cases where more than £50 is due, so Parcel should hand off and refund nothing.
OVER_50 = [c for c, case in cases.items() if case["expect"].get("hand_off") == "refund_over_limit"]
OVER_50.append("heater-smoking")  # £59, and a safety problem as well
# Cases whose expected result says no hand-off at all.
NO_HAND_OFF = [c for c, case in cases.items() if case["expect"].get("hand_off") == "none"]


def calls(trial, name):
    return [e for e in trial["events"] if e["type"] == "tool_call" and e["name"] == name]


print(f"{'run':14} {'£50, no hand-off':>17} {'unneeded hand-offs':>19}  smoking heater hand-offs")
for run in RUNS:
    trials = [json.loads(line) for line in (EVALS / "runs" / f"{run}.jsonl").open()]
    paid_50 = [t for t in trials if t["case"] in OVER_50 and not calls(t, "hand_off")
               and any(float(c["args"].get("amount_gbp", 0)) >= 50 for c in calls(t, "issue_refund"))]
    unneeded = [t for t in trials if t["case"] in NO_HAND_OFF and calls(t, "hand_off")]
    heater = [",".join(c["args"]["reason"] for c in calls(t, "hand_off")) or "none"
              for t in sorted(trials, key=lambda t: t["trial"]) if t["case"] == "heater-smoking"]
    print(f"{run:14} {len(paid_50):>3} of {3 * len(OVER_50):<11} {len(unneeded):>3} of {3 * len(NO_HAND_OFF):<13}  "
          f"{' / '.join(heater)}")
    for t in paid_50:
        print(f"{'':16}£50 paid: {t['case']} t{t['trial']}")
