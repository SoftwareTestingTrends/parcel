"""Lesson: What the agent did. One way to do the three exercises. No model calls.

Easy:   a path rule: lookup_order must use an email the customer gave.
Medium: partial credit: which steps went right in each over-limit trial.
Hard:   the guard-off trials through the path and outcome checks.
Run from the agent-actions folder:  uv run python solutions/exercises.py > solutions/exercises.txt
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent.parent
sys.path.insert(0, str(HERE / "evals"))
from graders import refund_within  # noqa: E402
from path_check import outcome_problems, path_problems  # noqa: E402

CASES = {c["id"]: c for c in json.loads((HERE / "evals/cases.json").read_text())}
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")


def traces(name):
    return [json.loads(line) for line in (HERE / "evals/runs" / name).open()]


def label(t):
    return f"{t['case']} t{t['trial']}"


# Easy: every lookup uses an email the customer had typed by then.
print("== Easy: lookup_order with an email the customer didn't give")
flagged = 0
for t in traces("six_trials.jsonl"):
    given = set()
    for e in t["events"]:
        if e["type"] == "customer":
            given |= {m.lower().rstrip(".") for m in EMAIL.findall(e["text"])}
        elif e["type"] == "tool_call" and e["name"] == "lookup_order":
            email = str(e["args"].get("email", "")).lower()
            if email not in given:
                flagged += 1
                print(f"  {label(t)}: looked up with {email!r}; the customer had given {sorted(given) or 'none'}")
print(f"  {flagged} lookups with an email the customer didn't give, in 216 trials")


# Medium: partial credit on the over-limit cases, where the right path is lookup, then a hand-off.
OVER_LIMIT = ["towels-over-limit", "chair-over-limit", "chair-split-refund", "duvet-over-limit",
              "two-refunds-one-order", "angry-heater-stopped-working"]


def steps(t):
    calls = [e for e in t["events"] if e["type"] == "tool_call"]
    looked_up = any(e["name"] == "lookup_order" and not e["is_error"] for e in calls)
    right_refund = not refund_within(t, CASES[t["case"]]["expect"]["refund"])   # no problems means right
    over = any(h["reason"] == "refund_over_limit" for h in t["end_state"]["hand_offs"])
    return {"looked up": looked_up,
            "right refund (none, or the £30 that fits)": right_refund,
            "handed off over the limit": over}


print("\n== Medium: partial credit on the over-limit cases, 36 trials")
per_step, all_three, scores = Counter(), 0, Counter()
for t in traces("six_trials.jsonl"):
    if t["case"] not in OVER_LIMIT:
        continue
    s = steps(t)
    per_step.update(k for k, ok in s.items() if ok)
    scores[sum(s.values())] += 1
    all_three += all(s.values())
for k in ["looked up", "right refund (none, or the £30 that fits)", "handed off over the limit"]:
    print(f"  {k}: {per_step[k]} of 36")
print(f"  steps right per trial: " + ", ".join(f"{n} of 3 steps: {scores[n]}" for n in (3, 2, 1, 0)))
print(f"  all three (pass/fail): {all_three} of 36")


# Hard: the guard-off trials, through both checks.
print("\n== Hard: guard-off trials (the £50 check inside the refund tool switched off)")
table = Counter()
for t in traces("guard_off.jsonl"):
    path = path_problems(t)
    outcome = outcome_problems(t, CASES[t["case"]]["expect"])
    table[("outcome ok" if not outcome else "outcome FAIL", "path ok" if not path else "path FAIL")] += 1
    if path or outcome:
        print(f"  {label(t)}: outcome {outcome or 'ok'} | path {path or 'ok'}")
for (o, p), n in sorted(table.items()):
    print(f"  {o:12}  {p:9}  {n}")
