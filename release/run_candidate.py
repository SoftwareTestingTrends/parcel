"""Record the candidate run for a change: every case in the eval set, 3 trials, with this commit's
prompt and Parcel's shipped model, on Gemma 4 through Ollama. Commit release/candidate.jsonl with
the change, and the release gate grades it in the pull request.

    PARCEL_BACKEND=ollama uv run python release/run_candidate.py

About 50 minutes for 108 conversations. Record it on a computer that's plugged in and not busy:
the gate compares response times with the baseline, and a busy computer is slower.
Resumes: a (case, trial) already in the file is skipped.
"""

import json
import time
from pathlib import Path

from parcel.assistant import Parcel
from parcel.config import Settings

HERE = Path(__file__).parent
TRIALS = 3

settings = Settings.from_env()
if settings.backend != "ollama":
    raise SystemExit("Set PARCEL_BACKEND=ollama: the baseline was recorded on Gemma 4.")
cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
out = HERE / "candidate.jsonl"
done = set()
if out.exists():
    done = {(r["case"], r["trial"]) for r in map(json.loads, out.read_text().splitlines()) if r}

with out.open("a", encoding="utf-8") as f:
    for trial in range(1, TRIALS + 1):
        for case in cases:
            if (case["id"], trial) in done:
                continue
            parcel = Parcel(settings)  # this commit's prompt and PROMPT_VERSION
            for message in case["messages"]:
                parcel.ask(message)
            record = {
                "case": case["id"],
                "trial": trial,
                "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
                **parcel.transcript.to_dict(),
            }
            f.write(json.dumps(record) + "\n")
            f.flush()
            print(case["id"], trial, flush=True)
