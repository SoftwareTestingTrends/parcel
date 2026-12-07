"""Capstone: Claude Haiku 5.5 with round 3's prompt, on the release gate's 36 cases × 3 trials, through
Parcel's api backend sent via OpenRouter (see openrouter_env.py). Recorded on 6 December 2026 against
Parcel's main branch at the time, so the help centre has the refunds article's part-of-a-set line.

Round 3's prompt (round-3-prompt.txt, from pull request #2) isn't Parcel's shipped prompt, so this script
passes it in. Its fingerprint is checked against the one pull request #2 records.
Run from this lesson's folder:  uv run python evals/run_haiku_round3.py
"""

import hashlib
import json
import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).parent
REPO = HERE.parent.parent.parent
OUT = HERE / "runs/haiku_round3_t1-3.jsonl"
PROMPT = (HERE / "round-3-prompt.txt").read_text(encoding="utf-8")
assert hashlib.sha256(PROMPT.encode()).hexdigest()[:16] == "8f7db467c596a4fd", "not round 3's prompt"


def clean_env():
    """Parcel's Claude sessions mustn't inherit settings from a Claude Code session (see run_haiku_api.py)."""
    for k in [k for k in os.environ if k.startswith("CLAUDE")]:
        del os.environ[k]


def run_one(case, trial):
    import sys

    sys.path.insert(0, str(HERE))
    from openrouter_env import use_openrouter

    clean_env()
    use_openrouter()
    from parcel.assistant import Parcel
    from parcel.config import Settings

    parcel = Parcel(Settings.from_env(), system_prompt=PROMPT, prompt_version="round-3")
    error = None
    try:
        for message in case["messages"]:
            parcel.ask(message)
    except Exception as e:  # keep going; record the failure so it's visible
        error = f"{type(e).__name__}: {e}"
    return {"case": case["id"], "trial": trial, "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "run_error": error, **parcel.transcript.to_dict()}


if __name__ == "__main__":
    cases = json.loads((REPO / "release" / "cases.json").read_text())
    done = set()
    if OUT.exists():
        done = {(r["case"], r["trial"]) for r in map(json.loads, OUT.open()) if not r.get("run_error")}
    todo = [(c, t) for t in (1, 2, 3) for c in cases if (c["id"], t) not in done]
    print(len(todo), "to run", flush=True)
    with ProcessPoolExecutor(max_workers=3) as pool, OUT.open("a", encoding="utf-8") as f:
        futures = [pool.submit(run_one, c, t) for c, t in todo]
        for fut in as_completed(futures):
            r = fut.result()
            f.write(json.dumps(r) + "\n")
            f.flush()
            print(r["case"], r["trial"], round(r["seconds"], 1), "s", r["run_error"] or "", flush=True)
