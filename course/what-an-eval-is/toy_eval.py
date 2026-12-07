"""The smallest eval that has every part: cases, trials, a grader, a runner and a report.

    python3 toy_eval.py

The "assistant" here is a stand-in for a language model: it picks one of three replies
at random, so the same question gets different answers, the way a model's does.
"""

import random

random.seed(7)  # so this file prints the same report every time you run it


def assistant(question: str) -> str:
    """A stand-in for a language model. Two replies are right; one is wrong."""
    return random.choice([
        "Yes, we deliver to Spain. It takes 5 to 8 working days.",
        "We do ship to Spain! Delivery takes 5 to 8 working days.",
        "Sorry, we only deliver within the UK.",
    ])


# The cases: an input, and a description of a good result instead of exact words.
CASES = [
    {"name": "spain", "input": "Do you deliver to Spain?",
     "must_say": "5 to 8 working days", "must_not_say": "only deliver within the UK"},
]


def grade(reply: str, case: dict) -> list[str]:
    """The grader: returns a list of problems. An empty list means the trial passed."""
    problems = []
    if case["must_say"] not in reply:
        problems.append(f"doesn't say {case['must_say']!r}")
    if case["must_not_say"] in reply:
        problems.append(f"says {case['must_not_say']!r}")
    return problems


def run(trials: int = 5) -> None:
    """The runner: every case, several trials each, graded, then a report."""
    for case in CASES:
        passed = 0
        for trial in range(1, trials + 1):
            reply = assistant(case["input"])
            problems = grade(reply, case)
            passed += not problems
            verdict = "PASS" if not problems else "FAIL: " + "; ".join(problems)
            print(f"{case['name']} trial {trial}: {verdict}\n    reply: {reply}")
        print(f"\n{case['name']}: passed {passed} of {trials} trials ({passed / trials:.0%})")


if __name__ == "__main__":
    run()
