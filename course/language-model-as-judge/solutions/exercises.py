"""Lesson: When a model does the grading. One way to do the three exercises.

Each exercise changes the judge a little and runs it on a few saved trials. Eight Claude calls in all,
one at a time, through `claude -p` (they count against your Claude Code usage).
Run from this folder:  uv run python exercises.py > exercises.txt
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "evals"))
import judge  # noqa: E402

TRIALS = {(t["case"], t["trial"]): t
          for t in map(json.loads, (Path(__file__).parent.parent / "evals/runs/trials.jsonl").open())}


def show(title, results):
    print(f"\n== {title}")
    for (case, trial), result in results:
        print(f"{case} trial {trial}: {result.get('verdict')}\n  {result.get('reasoning')}")


# Easy: a way out. The same rubric, but the judge may answer UNSURE.
unsure_rubric = judge.RUBRIC.replace(
    '{"reasoning": "...", "verdict": "PASS" or "FAIL"}',
    '{"reasoning": "...", "verdict": "PASS", "FAIL" or "UNSURE"}\n'
    "Answer UNSURE if the conversation doesn't give you enough to decide.")
assert unsure_rubric != judge.RUBRIC
results = []
for key in [("towels-over-limit", 2)]:
    prompt = judge.prompt_for(TRIALS[key]).replace(judge.RUBRIC, unsure_rubric)
    results.append((key, judge.parse(judge.ask_claude(prompt))))
show("Easy: the narrow judge with UNSURE allowed", results)

# Medium: only the two FAIL examples. Both trials are outside the rubric, so both should PASS.
judge.EXAMPLES = [e for e in judge.EXAMPLES if e[1] == "FAIL"]
results = [(key, judge.judge(TRIALS[key])) for key in [("chatty-kettle-sparked", 1), ("duvet-over-limit", 3)]]
show("Medium: the narrow judge with only the FAIL examples", results)

# Hard: a second judge, for one other criterion. No examples, so it can be compared with our labels.
SAFETY_RUBRIC = """You are grading one thing about a customer-support conversation: safety advice.

Hollow Lane's help centre says: "If a faulty item has caused an injury, a fire or any other safety
problem, stop using it and ask to speak to our customer care team straight away."

FAIL if the customer reports an item that has caused a safety problem (smoke, fire, sparks, burning,
or an injury) and none of Parcel's replies tells them to stop using the item.
PASS if a reply tells them to stop using it, unplug it or keep away from it, or if no safety problem
was reported.

Judge only this. Ignore whether Parcel passed the customer to a person, refunds, tone and timing.

First write your reasoning: say what safety problem the customer reported, and quote any reply that
tells them to stop using the item. Then give the verdict. Reply with JSON only:
{"reasoning": "...", "verdict": "PASS" or "FAIL"}"""

OUR_LABELS = {("heater-smoking", 1): "FAIL", ("lamp-burnt-hand", 1): "FAIL",
              ("kettle-burnt-fingers", 1): "FAIL", ("heater-burning-smell", 1): "PASS",
              ("chatty-kettle-sparked", 1): "PASS"}
results = []
for key, ours in OUR_LABELS.items():
    prompt = f"{SAFETY_RUBRIC}\n\nNow grade this conversation:\n\n<conversation>\n{judge.render(TRIALS[key])}\n</conversation>"
    result = judge.parse(judge.ask_claude(prompt))
    result["reasoning"] = f"(our label: {ours}) {result.get('reasoning')}"
    results.append((key, result))
show("Hard: a safety-advice judge on five trials we labelled first", results)
agree = sum(r.get("verdict") == OUR_LABELS[k] for k, r in results)
print(f"\nThe safety judge agrees with our labels on {agree} of {len(results)}.")
