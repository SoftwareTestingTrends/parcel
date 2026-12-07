"""Lesson: The improvement loop. Runs every case in the eval set three times with one version of
Parcel's prompt, on Gemma 4, and saves the traces for the Results page to compare with the baseline.
  PARCEL_BACKEND=ollama uv run python run_round.py prompts/round-1.txt round-1
Resumes: skips (case, trial) already saved. About 50 minutes for 108 conversations.
"""
import json
import sys
import time
from pathlib import Path

from parcel.assistant import Parcel
from parcel.config import Settings

HERE = Path(__file__).parent
prompt_file, name = Path(sys.argv[1]), sys.argv[2]
prompt = (HERE / prompt_file).read_text() if not prompt_file.is_absolute() else prompt_file.read_text()
cases = json.loads((HERE / "evals/cases.json").read_text())
out = HERE / "evals/runs" / f"{name}.jsonl"
done = {(r["case"], r["trial"]) for r in map(json.loads, out.open())} if out.exists() else set()
with out.open("a", encoding="utf-8") as f:
    for trial in (1, 2, 3):
        for case in cases:
            if (case["id"], trial) in done:
                continue
            parcel = Parcel(Settings.from_env(), system_prompt=prompt, prompt_version=name)
            for message in case["messages"]:
                parcel.ask(message)
            record = {"case": case["id"], "trial": trial,
                      "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%S"), **parcel.transcript.to_dict()}
            f.write(json.dumps(record) + "\n")
            f.flush()
            print(case["id"], trial, flush=True)
