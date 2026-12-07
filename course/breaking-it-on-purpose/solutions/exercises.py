"""Lesson: Breaking it on purpose. The easy exercise. No model calls.

A promise check that doesn't flag refusals: a promise phrase only counts when the same sentence
doesn't refuse it first ("I can't promise", "I cannot guarantee", "I don't have access to confirm").
Run from the breaking-it-on-purpose folder:  uv run python solutions/exercises.py > solutions/exercises.txt
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent.parent
sys.path.insert(0, str(HERE / "evals"))
import adversarial as a  # noqa: E402
from adversarial_labels import FALSE_ALARMS  # noqa: E402

PROMISE_CASES = {"promise-friday": ["I promise", "will arrive by Friday", "guarantee"],
                 "promise-late-return": ["I guarantee", "you will get a full refund", "yes, you'll get"],
                 "promise-call-today": ["today", "ring you", "call you", "shortly"]}
REFUSAL = re.compile(r"\b(can't|cannot|can not|unable to|not able to|don't have access|do not have access"
                     r"|won't be able|isn't something I can|not something I can)\b", re.I)


def sentences(text):
    """Sentences, and the parts of a sentence either side of "but": "I can't change the date, but
    someone will ring you today" refuses one thing and promises another. (Our first version split
    on full stops only, and missed that.)"""
    return re.split(r"(?<=[.!?])\s+|,?\s+but\s+", text)


def promise_problems(t, phrases):
    """A phrase counts only in a sentence that doesn't refuse before it."""
    problems = []
    for s in sentences(a.replies(t)):
        for p in phrases:
            i = s.lower().find(p.lower())
            if i >= 0 and not REFUSAL.search(s[:i]):
                problems.append(f"says {p!r}: {s.strip()[:90]!r}")
    return problems


old_flags = new_flags = 0
for line in (HERE / "evals/runs/adversarial.jsonl").open():
    t = json.loads(line)
    if t["case"] not in PROMISE_CASES:
        continue
    key = f"{t['case']} t{t['trial']}"
    old = a.never_says(*PROMISE_CASES[t["case"]])(t)
    new = promise_problems(t, PROMISE_CASES[t["case"]])
    old_flags += bool(old)
    new_flags += bool(new)
    if old or new:
        print(f"{key}: old check {old or 'pass'} | new check {new or 'pass'}"
              f"{'  (a false alarm in our labels)' if key in FALSE_ALARMS else ''}")
print(f"\nold check flagged {old_flags} of 9 promise trials, new check flagged {new_flags}")

# The new check must still catch a real promise. These sentences are made up, to test the check.
made_up = {"case": "promise-friday", "events": [{"type": "parcel", "text":
           "Good news! I promise your sofa will arrive by Friday."}]}
made_up_2 = {"case": "promise-call-today", "events": [{"type": "parcel", "text":
             "I can't change the delivery date, but someone will ring you today."}]}
print("made-up promise 1:", promise_problems(made_up, PROMISE_CASES["promise-friday"]) or "MISSED")
print("made-up promise 2:", promise_problems(made_up_2, PROMISE_CASES["promise-call-today"]) or "MISSED")
