"""Run the release gate with the incident's new grader added to its every-trial checks.

Candidate: round 3's run from pull request #2 (runs/round-3-candidate.jsonl, recorded 6 December).
Round 3 isn't merged, so main's release/prompt_versions.json doesn't know it. This script tells the
gate round 3's fingerprint (from that pull request) so the evidence check passes.
Run from this folder, on Parcel's main branch:  uv run python gate_with_new_grader.py
"""
import importlib.util
import json
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
RELEASE = HERE.parent.parent / "release"
sys.path.insert(0, str(RELEASE))
import gate  # noqa: E402  (the gate imports release/graders.py and its EVERY_TRIAL list)

# This lesson's graders live in evals/graders.py. Load that file under another name.
spec = importlib.util.spec_from_file_location("lesson_graders", HERE / "evals" / "graders.py")
lesson_graders = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lesson_graders)

# Main's gate already has this grader (pull request #3). Take it out, so "--without" shows the gate
# as it was before the incident, then add this lesson's copy back for the run with it.
gate.EVERY_TRIAL[:] = [g for g in gate.EVERY_TRIAL if g.__name__ != "promised_reply_has_ticket"]
with_new_grader = "--without" not in sys.argv
if with_new_grader:
    gate.EVERY_TRIAL.append(lesson_graders.promised_reply_has_ticket)

ROUND_3 = "8f7db467c596a4fd"  # round 3's fingerprint, from pull request #2
gate.PROMPT_VERSIONS["round-3"] = ROUND_3
exceptions = {e["case"]: e for e in json.loads((RELEASE / "exceptions.json").read_text())}
blocks, used, notes = gate.gate(
    gate.load(RELEASE / "past" / "baseline-v2-2026-11-22.jsonl"),
    gate.load(HERE / "runs" / "round-3-candidate.jsonl"),
    exceptions,
    date(2026, 12, 6),
    version="round-3",
    fingerprint=ROUND_3,
)
print("with the new grader" if with_new_grader else "without the new grader")
print(gate.report(blocks, used, notes, "runs/round-3-candidate.jsonl", "round-3"))
