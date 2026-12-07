"""Hard exercise: add a Christmas article to the help centre and rerun week 2's 30 Christmas questions.
Runs each once on Gemma 4 (Ollama), prompt v2, and saves the traces to solutions/christmas_rerun.jsonl.
Resumable. Run from the lesson's folder:  uv run python solutions/christmas_rerun.py
"""
import json
import sys
from pathlib import Path

from parcel.assistant import Parcel
from parcel.config import Settings
from parcel.knowledge import HelpCentre, load_articles

sys.path.insert(0, ".")
from live_traffic import CONVERSATIONS  # noqa: E402

HERE = Path(__file__).parent
# The shipped articles plus the new one. Parcel's own help centre isn't changed.
articles = load_articles() + load_articles(HERE / "help_centre_extra")
CHRISTMAS = [c for c in CONVERSATIONS if 246 <= int(c[0][1:]) <= 275]

out = HERE / "christmas_rerun.jsonl"
done = {json.loads(line)["conversation"] for line in out.open()} if out.exists() else set()
with out.open("a", encoding="utf-8") as f:
    for cid, week, day, messages in CHRISTMAS:
        if cid in done:
            continue
        parcel = Parcel(Settings.from_env(backend="ollama", trace_dir="runs/traces"), help_centre=HelpCentre(articles))
        for m in messages:
            parcel.ask(m)
        record = {"conversation": cid, "week": week, "day": day, **parcel.transcript.to_dict()}
        f.write(json.dumps(record) + "\n")
        f.flush()
        print(cid, parcel.transcript.final_reply[:100].replace("\n", " "), flush=True)
