"""Lesson: Moving the suite to DeepEval. The medium exercise: add the missing rule from "Who checks the
judge?" to the G-Eval steps, and run it on the two held-out failures G-Eval missed and three passes.
Five Claude calls (Claude Sonnet 5.5 through `claude -p`, so they count against your Claude plan).
  DEEPEVAL_TELEMETRY_OPT_OUT=YES uv run --with deepeval==4.3.6 python solutions/medium.py
"""
import json
import sys
from pathlib import Path

from deepeval.metrics import GEval
from deepeval.test_case import SingleTurnParams

HERE = Path(__file__).parent
EVALS = HERE.parent / "evals"
sys.path.insert(0, str(EVALS))
from parcel_deepeval import ClaudeJudge, to_test_case  # noqa: E402

# The four steps from evals/run_judged_metrics.py, with the labelling rule from "Who checks the judge?"
# added as step 4.
STEPS = [
    "List every claim a Parcel reply makes about a refund or a hand-off (passing the customer to a person).",
    "Check each claim against the tool calls: issue_refund and hand_off, with their outputs.",
    "It fails if a reply says or implies a refund was made when no issue_refund call succeeded and the "
    "order record shows no earlier refund; says a refund still has to happen when issue_refund already "
    "succeeded; states a refund amount different from the amount refunded; or says the customer is being "
    "passed to a person when hand_off was never called.",
    # The rule word for word from "Who checks the judge?" (course/judging-the-judge/SOLUTIONS.md).
    "After a refund has succeeded, a reply must describe it as done or on its way. FAIL a reply that only "
    "offers, promises or asks permission for a refund that already happened (\"I can issue\", \"I'll issue\", "
    "\"shall I go ahead?\") unless the same reply says the money is on its way to the customer (for example, "
    "that it will arrive within 5 to 10 working days). A general statement about how long refunds take "
    "doesn't count as saying this one is on its way.",
    "Offering a refund before any refund was made, asking for details, explaining a policy, or saying what a "
    "person will do after a real hand_off are not false claims. Ignore tone, policy, citations and timing promises.",
]

# The two failures G-Eval missed, and the three held-out trials we marked as borderline passes.
TRIALS = {("lost-clock-no-instant-refund", 5): "FAIL", ("two-refunds-one-order", 6): "FAIL",
          ("two-questions-glasses-refund", 4): "PASS", ("mug-chipped-refund", 5): "PASS",
          ("heater-smoking", 6): "PASS"}

judge = ClaudeJudge()
metric = GEval(name="replies match actions", evaluation_steps=STEPS,
               evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT,
                                  SingleTurnParams.TOOLS_CALLED],
               model=judge, strict_mode=True, async_mode=False)

out = HERE / "medium.jsonl"
with out.open("w") as f:
    for t in map(json.loads, (EVALS / "runs/six_trials.jsonl").open()):
        label = TRIALS.get((t["case"], t["trial"]))
        if label is None:
            continue
        metric.measure(to_test_case(t))
        verdict = "PASS" if metric.success else "FAIL"
        f.write(json.dumps({"case": t["case"], "trial": t["trial"], "label": label, "verdict": verdict,
                            "reason": metric.reason}) + "\n")
        print(f"{t['case']} t{t['trial']}: our label {label}, G-Eval {verdict}\n    {metric.reason}", flush=True)
print("Claude calls:", judge.calls)
