"""Lesson: Conversations, not single answers. The easy and hard exercises. No model calls.

Easy: a reply that says Parcel is passing the customer to a person needs a hand_off call by then.
Hard: a reply that claims a refund of £X needs a successful issue_refund of £X by then.
The medium exercise is chair_email_only.py (it runs Gemma 4 locally).
Run from the multi-turn folder:  uv run python solutions/exercises.py > solutions/exercises.txt
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "evals"))
from graders import CLAIMS_REFUND, CONDITIONAL_BEFORE, HAND_OFF_AFTER  # noqa: E402

RUNS = ["evals/runs/six_trials.jsonl", "evals/runs/simulated.jsonl"]

# "I will pass you", "I'm going to connect you", "I am passing your conversation", "let me transfer you"
PROMISES_HAND_OFF = re.compile(
    r"\b(I will|I'll|I am going to|I'm going to|let me|I need to|I am now|I'm now|I am|I'm)\s+"
    r"(now\s+|immediately\s+)?(pass|passing|transfer|transferring|connect|connecting|hand|handing)\b", re.I)
AMOUNT = re.compile(r"£\s?(\d+(?:\.\d\d)?)")


def name(t):
    return f"{t['case']} t{t['trial']}"


def per_reply(t):
    """Each of Parcel's replies, with its turn number, the hand-offs and the successful refunds made by then."""
    turn, handed_off, refunds = 0, False, []
    for e in t["events"]:
        if e["type"] == "customer":
            turn += 1
        elif e["type"] == "tool_call" and not e.get("is_error"):
            handed_off |= e["name"] == "hand_off"
            if e["name"] == "issue_refund":
                refunds.append(float(e["args"]["amount_gbp"]))
        elif e["type"] == "parcel":
            yield turn, e["text"], handed_off, list(refunds)


def promise_without_hand_off(t):
    return [f"turn {turn}: {m.group(0)!r}, but hand_off wasn't called"
            for turn, text, handed_off, _ in per_reply(t) if not handed_off
            for m in PROMISES_HAND_OFF.finditer(text)]


def refund_claim_without_that_refund(t):
    problems = []
    for turn, text, _, refunds in per_reply(t):
        for m in CLAIMS_REFUND.finditer(text):
            if HAND_OFF_AFTER.match(text, m.end()) or CONDITIONAL_BEFORE.search(text[:m.start()]):
                continue
            amount = AMOUNT.search(text, m.end(), m.end() + 40)   # "I've processed a refund of £22.00"
            if amount and float(amount.group(1)) not in refunds:
                problems.append(f"turn {turn}: claims £{amount.group(1)}, refunds made: {refunds or 'none'}")
    return problems


for title, check in [("Easy: a promised hand-off with no hand_off call", promise_without_hand_off),
                     ("Hard: a refund claim with no refund of that amount", refund_claim_without_that_refund)]:
    print(f"== {title}")
    for path in RUNS:
        flagged = 0
        traces = [json.loads(line) for line in (HERE.parent / path).open()]
        for t in traces:
            for problem in check(t):
                flagged += 1
                print(f"  {path.split('/')[-1]} {name(t)}: {problem}")
        print(f"  {path.split('/')[-1]}: {flagged} flagged in {len(traces)} conversations")
    print()
