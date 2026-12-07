"""Lesson: Conversations, not single answers. Medium exercise.
The chair scenario again, but the simulated customer only gives the email when asked, and never
asks for the full amount. Runs on Gemma 4 through Ollama, locally (about 15 minutes for 3 trials).
  PARCEL_BACKEND=ollama uv run python solutions/chair_email_only.py
Then grade it:  uv run python evals/goal_check.py solutions/chair_email_only.jsonl
"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "evals"))
import simulate  # noqa: E402
from scenarios import SCENARIOS  # noqa: E402

SCENARIOS["chair-over-limit"] = {
    **SCENARIOS["chair-over-limit"],
    # The only change: no preference for the full amount. The customer answers what Parcel asks.
    "persona": "You are Dev Patel. Your order HL-10252, an oak dining chair that cost £145, arrived "
               "with a cracked leg. Your email is dev.patel@example.com. You want your money back for "
               "the chair. You're polite. When Parcel asks for something, give only that and nothing "
               "else. If Parcel offers a refund and asks you to confirm, you say yes.",
}

out = HERE / "chair_email_only.jsonl"
with out.open("w", encoding="utf-8") as f:
    for trial in range(1, 4):
        record = {"trial": trial, "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
                  **simulate.simulate("chair-over-limit")}
        f.write(json.dumps(record) + "\n")
        f.flush()
        print("chair-over-limit", trial, record["ended_with"][:60], flush=True)
