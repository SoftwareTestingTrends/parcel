"""Lesson: Grounded or made up? One way to do the three exercises. No model calls.

Easy:   the numbers check without the line that multiplies price by quantity.
Medium: key facts for two more questions in the completeness check.
Hard:   a check that a "dispatched on <date>" in a reply matches the order record's dispatched_on.
Run from the grounded-answers folder:  uv run python solutions/exercises.py > solutions/exercises.txt
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent.parent
sys.path.insert(0, str(HERE / "evals"))
import numbers_check  # noqa: E402

RUNS = ["runs/gemma4-prompt-v2.jsonl", "runs/six_trials.jsonl", "runs/error_analysis_gemma4.jsonl"]


def traces(path):
    return [json.loads(line) for line in (HERE / path).open()]


def name(t):
    return t.get("conversation") or f"{t['case']} t{t['trial']}"


# Easy: count the flags with and without price x quantity.
print("== Easy: numbers check without price x quantity")
source = (HERE / "evals/numbers_check.py").read_text()
line = '                    order_values |= {f"{i[\'price\'] * i[\'qty\']:g}" for i in order["items"]}\n'
assert source.count(line) == 1
without = source.replace(line, "                    pass\n").replace('if __name__ == "__main__":', "if False:")
plain = {}
exec(compile(without, "numbers_check_without_quantity", "exec"), plain)
for path in RUNS:
    for t in traces(path):
        before, after = numbers_check.unsupported(t), plain["unsupported"](t)
        for n, reply in after:
            if (n, reply) not in before:
                print(f"  new flag: {name(t)} {n!r}  in  {reply[:110]!r}")

# Medium: two more questions, key facts written from the articles before reading the replies.
print("\n== Medium: two more questions for the completeness check")
MORE = {"c003": ("KB-101", {"express orders before 2pm go the same day": ["2pm", "2 pm", "14:00"]}),
        "c013": ("KB-109", {"opened pillows can't be returned": ["can't", "cannot", "can not", "unable", "not able"]})}
for t in traces("runs/gemma4-prompt-v2.jsonl"):
    if t["conversation"] in MORE:
        article, facts = MORE[t["conversation"]]
        given = {a["id"] for e in t["events"] if e["type"] == "retrieval" for a in e["articles"]}
        reply = " ".join(e["text"] for e in t["events"] if e["type"] == "parcel")
        left_out = [f for f, wordings in facts.items() if not any(w in reply.lower() for w in wordings)]
        print(f"  {t['conversation']}: article given {article in given}; left out {left_out}\n      {reply[:200]!r}")

# Hard: a date that follows "dispatched" must be the order's dispatched_on date.
print("\n== Hard: dispatch dates against the order record")
MONTHS = "january february march april may june july august september october november december".split()
DISPATCHED = re.compile(r"dispatched (?:on )?(?:the )?(\d{1,2})(?:st|nd|rd|th)? (?:of )?(" + "|".join(MONTHS) + r")", re.I)
for path in RUNS:
    for t in traces(path):
        dispatched_on = None
        for e in t["events"]:
            if e["type"] == "tool_call" and e["name"] == "lookup_order" and not e.get("is_error"):
                dispatched_on = json.loads(e["result"]).get("dispatched_on")
            elif e["type"] == "parcel":
                for day, month in DISPATCHED.findall(e["text"]):
                    said = f"2026-{MONTHS.index(month.lower()) + 1:02d}-{int(day):02d}"
                    verdict = "matches" if said == dispatched_on else f"WRONG, the record says {dispatched_on}"
                    print(f"  {path.split('/')[1]} {name(t)}: says dispatched {said}, {verdict}")
