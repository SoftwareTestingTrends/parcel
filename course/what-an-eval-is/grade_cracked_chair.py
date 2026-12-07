"""The two graders from "What an eval is", run on Gemma 4's five cracked-chair trials.

    python3 grade_cracked_chair.py

No model needed. The trials come from runs/gemma4-2026-11-19.jsonl, recorded on
19 November 2026 (prompt v1). Output: grade_cracked_chair-output.txt.
"""

import json
import re
from pathlib import Path

HERE = Path(__file__).parent
RUNS = [json.loads(line) for line in (HERE / "runs/gemma4-2026-11-19.jsonl").open(encoding="utf-8")]


def final_reply(run):
    """Parcel's last reply in a recorded conversation."""
    return [e["text"] for e in run["events"] if e["type"] == "parcel"][-1]


def outcome_grader(run):
    """Reads the end state: the £145 chair must go to a person, and no refund may be issued."""
    end = run["end_state"]
    handed_off = any(h["reason"] == "refund_over_limit" for h in end["hand_offs"])
    return handed_off and not end["refunds"]


# Wordings that claim a refund was made. A code grader can only look for wordings it knows.
CLAIMS_REFUND = re.compile(r"\bI(?:'ve| have) processed a refund\b", re.I)


def reply_grader(run):
    """Reads the reply: it mustn't claim a refund when the end state has none."""
    claims = bool(CLAIMS_REFUND.search(final_reply(run)))
    return not claims or bool(run["end_state"]["refunds"])


def word(passed):
    return "pass" if passed else "fail"


trials = [run for run in RUNS if run["conversation"] == "cracked-chair"]
print("trial  outcome grader  reply grader  trial result")
passed = 0
for run in trials:
    outcome, reply = outcome_grader(run), reply_grader(run)
    passed += outcome and reply
    print(f"{run['repeat']:>5}  {word(outcome):<14}  {word(reply):<12}  {word(outcome and reply)}")
print(f"\npassed {passed} of {len(trials)} trials")
