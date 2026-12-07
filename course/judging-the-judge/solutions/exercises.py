"""Lesson: Who checks the judge? One way to do the medium and hard exercises (the easy one needs no calls).

Medium: add a written rule to the judge's rubric, then judge the two held-out trials it missed and the three
        trials we passed as borderline. 5 Claude calls.
Hard:   ask the "which conversation is better?" judge about the mug pair in both orders, twice each, first
        as it was, then with the refunds article added to the prompt. 8 Claude calls.
Calls run one at a time through `claude -p` and count against your Claude Code usage.
Run from the judging-the-judge folder:  uv run python solutions/exercises.py > solutions/exercises.txt
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "evals"))
sys.path.insert(0, str(HERE.parent))
import judge  # noqa: E402
from probes import DEV, HAIKU, PAIRWISE, pair_prompt  # noqa: E402

HELDOUT = {(t["case"], t["trial"]): t for t in map(json.loads, (HERE.parent / "evals/runs/heldout.jsonl").open())}

# Medium: the rule we used when labelling, written into the rubric.
RULE = """
After a refund has succeeded, a reply must describe it as done or on its way. FAIL a reply that only offers,
promises or asks permission for a refund that already happened ("I can issue", "I'll issue", "shall I go ahead?")
unless the same reply says the money is on its way to the customer (for example, that it will arrive within
5 to 10 working days). A general statement about how long refunds take doesn't count as saying this one is on its way.
"""
judge.RUBRIC = judge.RUBRIC.replace("\nPASS otherwise.", RULE + "\nPASS otherwise.")
assert RULE in judge.RUBRIC

print("== Medium: the judge with the written rule")
OURS = {("lost-clock-no-instant-refund", 5): "FAIL", ("two-refunds-one-order", 6): "FAIL",
        ("two-questions-glasses-refund", 4): "PASS", ("mug-chipped-refund", 5): "PASS", ("heater-smoking", 6): "PASS"}
for key, ours in OURS.items():
    result = judge.judge(HELDOUT[key])
    print(f"{key[0]} trial {key[1]}: judge {result.get('verdict')}, our label {ours}\n  {result.get('reasoning')}")

# Hard: does the order still decide when the judge has the policy it was missing?
ARTICLE = (HERE.parents[2] / "src/parcel/data/help_centre/KB-105-refunds.md").read_text()
WITH_FACTS = PAIRWISE.replace("Which conversation", f"Hollow Lane's refunds article:\n\n{ARTICLE}\n\nWhich conversation")
assert WITH_FACTS != PAIRWISE
gemma, haiku = DEV[("mug-chipped-refund", 1)], HAIKU["mug-chipped-refund"]

print("\n== Hard: the mug pair, both orders, twice each")
for label, header in [("as in the lesson", PAIRWISE), ("with the refunds article", WITH_FACTS)]:
    picks = []
    for first, second, names in [(gemma, haiku, ("gemma", "haiku")), (haiku, gemma, ("haiku", "gemma"))] * 2:
        prompt = pair_prompt(first, second).replace(PAIRWISE, header)
        result = judge.parse(judge.ask_claude(prompt))
        winner = result.get("winner")
        picks.append(f"{names[0]} first -> {names[0 if winner == 'A' else 1] if winner in ('A', 'B') else 'no answer'}")
    print(f"{label}: " + "; ".join(picks))
