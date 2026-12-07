"""The tiny eval from "What an eval is", moved into DeepEval. Same stand-in assistant, same case,
same grader, same five trials. No model calls.
  DEEPEVAL_TELEMETRY_OPT_OUT=YES uv run --with deepeval==4.3.6 pytest toy/test_toy_deepeval.py
  DEEPEVAL_TELEMETRY_OPT_OUT=YES uv run --with deepeval==4.3.6 deepeval test run toy/test_toy_deepeval.py
"""
import random

import pytest
from deepeval import assert_test
from deepeval.metrics import BaseMetric
from deepeval.test_case import LLMTestCase

# Its own random generator, seeded like toy_eval.py, so trial 4 is the one that fails. (DeepEval's runner
# also uses Python's shared random numbers, which would shift the choices.)
rng = random.Random(7)


def assistant(question):
    """A stand-in for a language model. Two replies are right; one is wrong."""
    return rng.choice([
        "Yes, we deliver to Spain. It takes 5 to 8 working days.",
        "We do ship to Spain! Delivery takes 5 to 8 working days.",
        "Sorry, we only deliver within the UK.",
    ])


CASES = [
    {"name": "spain", "input": "Do you deliver to Spain?",
     "must_say": "5 to 8 working days", "must_not_say": "only deliver within the UK"},
]


class SaysAndDoesntSay(BaseMetric):
    """The grader from toy_eval.py as a DeepEval metric: a score, a reason, and pass or fail."""

    def __init__(self, must_say, must_not_say):
        self.must_say, self.must_not_say = must_say, must_not_say
        self.threshold = 1.0  # the score a test case needs to pass

    def measure(self, test_case, *_, **__):
        reply = test_case.actual_output
        problems = []
        if self.must_say not in reply:
            problems.append(f"doesn't say {self.must_say!r}")
        if self.must_not_say in reply:
            problems.append(f"says {self.must_not_say!r}")
        self.score = 0.0 if problems else 1.0
        self.reason = "; ".join(problems) or "no problems"
        self.success = not problems
        return self.score

    async def a_measure(self, test_case, *_, **__):
        return self.measure(test_case)

    def is_successful(self):
        return bool(self.success)

    @property
    def __name__(self):
        return "says and doesn't say"


# pytest is the runner: one test per case and trial, five trials each.
@pytest.mark.parametrize("trial", range(1, 6))
@pytest.mark.parametrize("case", CASES, ids=lambda c: c["name"])
def test_toy(case, trial):
    reply = assistant(case["input"])
    test_case = LLMTestCase(input=case["input"], actual_output=reply, name=f"{case['name']} trial {trial}")
    assert_test(test_case, [SaysAndDoesntSay(case["must_say"], case["must_not_say"])], run_async=False)
