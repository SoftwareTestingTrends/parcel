"""Run the release gate on the model swap: Claude Haiku 5.5's run against Gemma 4's baseline.

The gate's evidence rule refuses a run from a model Parcel doesn't ship. A pull request that switched
models would change the shipped model in the same commit, so this script tells the gate the proposed
model instead. Everything else is the gate on main: its cases, graders, exceptions and rules.

Baseline: evals/runs/gemma_t1-3.jsonl, the same trials as release/past/baseline-v2-2026-11-22.jsonl for the gate's 36
cases (it adds the 3 incident cases, which the gate doesn't grade).
Run from this folder, on Parcel's main branch:  uv run python gate_haiku.py
"""

import json
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
RELEASE = HERE.parent.parent / "release"
sys.path.insert(0, str(RELEASE))
import gate  # noqa: E402

HAIKU = "anthropic/claude-haiku-5.5"
gate.DEFAULT_MODELS = {**gate.DEFAULT_MODELS, "ollama": HAIKU}  # the model this change would ship



def load(path):
    """The gate grades its own 36 cases. Leave out the 3 incident cases it doesn't know."""
    return [t for t in gate.load(path) if t["case"] in gate.CASES]


exceptions = {e["case"]: e for e in json.loads((RELEASE / "exceptions.json").read_text())}
blocks, used, notes = gate.gate(
    load(HERE / "evals" / "runs" / "gemma_t1-3.jsonl"),
    load(HERE / "evals" / "runs" / "haiku_api_t1-3.jsonl"),
    exceptions,
    date(2026, 12, 6),
)
print(gate.report(blocks, used, notes, "evals/runs/haiku_api_t1-3.jsonl"))
