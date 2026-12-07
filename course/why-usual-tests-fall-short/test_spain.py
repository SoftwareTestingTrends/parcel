"""The exact-match test from "Why your usual tests fall short", on five recorded Gemma 4 replies.

    uv run pytest test_spain.py -v

No model needed. The replies come from runs/gemma4-2026-11-19.jsonl: Gemma 4's answers to
"Do you deliver to Spain?", recorded five times on 19 November 2026 (prompt v1).

Exercise: change the assert to the "contains" version from the lesson and run it again.
"""

import json
from pathlib import Path

import pytest

HERE = Path(__file__).parent
RUNS = [json.loads(line) for line in (HERE / "runs/gemma4-2026-11-19.jsonl").open(encoding="utf-8")]


def final_reply(run):
    """Parcel's last reply in a recorded conversation."""
    return [e["text"] for e in run["events"] if e["type"] == "parcel"][-1]


SPAIN = [run for run in RUNS if run["conversation"] == "spain"]

# The test most of us would write first: save the first reply and expect it every time.
EXPECTED = final_reply(SPAIN[0])


@pytest.mark.parametrize("run", SPAIN, ids=lambda run: f"run {run['repeat']}")
def test_spain(run):
    reply = final_reply(run)
    assert reply == EXPECTED
