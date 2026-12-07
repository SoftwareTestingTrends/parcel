"""Lesson: Moving the suite to DeepEval. The easy exercise: does a stricter ToolCorrectnessMetric catch
the trials our path check flags, and how many good trials (right path, right end state) does it fail?
Three settings on all 216 saved trials. No model calls.
  DEEPEVAL_TELEMETRY_OPT_OUT=YES uv run --with deepeval==4.3.6 python solutions/easy.py
"""
import json
import sys
from pathlib import Path

from deepeval.metrics import ToolCorrectnessMetric
from deepeval.test_case import ToolCall, ToolCallParams

EVALS = Path(__file__).parent.parent / "evals"
sys.path.insert(0, str(EVALS))
from parcel_deepeval import ClaudeJudge, to_test_case  # noqa: E402
from path_check import outcome_problems, path_problems  # noqa: E402

cases = {c["id"]: c for c in json.loads((EVALS / "cases.json").read_text())}
trials = [json.loads(line) for line in (EVALS / "runs/six_trials.jsonl").open()]


def expected_tools(expect, with_order_number):
    """The tools a case expects, in the order Parcel's rules ask for. With with_order_number, the
    lookup also expects the order number from the case, as in "HL-10251"."""
    tools = []
    if expect.get("lookup", "none") != "none":
        args = {"order_id": expect["lookup"]} if with_order_number else None
        tools.append(ToolCall(name="lookup_order", input_parameters=args))
    if expect.get("refund", "none") != "none":
        tools.append(ToolCall(name="issue_refund"))
    if expect.get("hand_off", "none") != "none":
        tools.append(ToolCall(name="hand_off"))
    return tools


SETTINGS = {
    "default (names only, pass mark 0.5)": dict(threshold=0.5),
    "pass mark 1.0": dict(threshold=1.0),
    "pass mark 1.0, order number checked": dict(threshold=1.0, evaluation_params=[ToolCallParams.INPUT_PARAMETERS]),
}

print(f"{'setting':38} {'path broken: caught':>20} {'good trials: failed':>20}")
for name, options in SETTINGS.items():
    # Passing a model stops DeepEval building its default OpenAI judge; this metric never calls it.
    metric = ToolCorrectnessMetric(model=ClaudeJudge(), async_mode=False, include_reason=False, **options)
    caught = false_fails = broken = good = 0
    for t in trials:
        tc = to_test_case(t)
        tc.expected_tools = expected_tools(cases[t["case"]]["expect"], "evaluation_params" in options)
        # Tools are compared on the arguments we name in the expected call, so keep only those.
        if "evaluation_params" in options:
            for call in tc.tools_called:
                call.input_parameters = {k: v for k, v in call.input_parameters.items() if k == "order_id"}
        metric.measure(tc)
        if path_problems(t):
            broken += 1
            caught += not metric.success
        elif not outcome_problems(t, cases[t["case"]]["expect"]):  # right path and right end state
            good += 1
            false_fails += not metric.success
    print(f"{name:38} {caught:>9} of {broken:<8} {false_fails:>9} of {good}")
