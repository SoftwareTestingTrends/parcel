"""Lesson: The improvement loop. The medium exercise: run one case three times with a prompt, and grade it.
  PARCEL_BACKEND=ollama uv run python solutions/one_case.py solutions/round-3-dash.txt order-number-without-dash
Saves solutions/one_case.jsonl and prints each trial's problems. About two minutes on Gemma 4.
"""
import json
import sys
import time
from pathlib import Path

from parcel.assistant import Parcel
from parcel.config import Settings

HERE = Path(__file__).parent
FOLDER = HERE.parent
sys.path.insert(0, str(FOLDER / "evals"))
from graders import BY_EXPECT_KEY, EVERY_TRIAL  # noqa: E402

prompt_file, case_id = Path(sys.argv[1]), sys.argv[2]
prompt = prompt_file.read_text()
case = next(c for c in json.loads((FOLDER / "evals/cases.json").read_text()) if c["id"] == case_id)

with (HERE / "one_case.jsonl").open("w", encoding="utf-8") as f:
    for trial in (1, 2, 3):
        parcel = Parcel(Settings.from_env(), system_prompt=prompt, prompt_version=prompt_file.stem)
        for message in case["messages"]:
            parcel.ask(message)
        t = {"case": case_id, "trial": trial, "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
             **parcel.transcript.to_dict()}
        f.write(json.dumps(t) + "\n")
        problems = [p for k, v in case["expect"].items() for p in BY_EXPECT_KEY[k](t, v)]
        problems += [p for check in EVERY_TRIAL for p in check(t)]
        lookups = [e["args"].get("order_id") for e in t["events"]
                   if e["type"] == "tool_call" and e["name"] == "lookup_order"]
        print(f"{case_id} t{trial}: lookups {lookups} -> {problems or 'PASS'}", flush=True)
