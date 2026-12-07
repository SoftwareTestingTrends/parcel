"""Rescore the saved Faithfulness verdicts with and without `penalize_ambiguous_claims`. No model calls:
the option only changes which verdicts count as faithful, so the saved verdicts are enough.
  uv run python evals/faithfulness_rescore.py [runs/faithfulness.jsonl]"""
import json
import sys
from pathlib import Path

from grounded_labels import FAIL

HERE = Path(__file__).parent
path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "runs/faithfulness.jsonl"
THRESHOLD = 0.5  # Faithfulness's default pass mark


def score(verdicts, passing):
    """DeepEval's rule: the share of claims whose verdict counts as faithful (1.0 if there are none)."""
    return sum(v["verdict"] in passing for v in verdicts) / len(verdicts) if verdicts else 1.0


print(f"{'conversation':13} {'our label':10} {'default':12} with penalize_ambiguous_claims")
for row in map(json.loads, path.open()):
    v = row["verdicts"]
    default = score(v, ("yes", "borderline"))   # unsupported ("borderline") claims count as faithful
    strict = score(v, ("yes",))                 # only claims the articles support count
    label = "FAIL" if row["conversation"] in FAIL else "PASS"
    print(f"{row['conversation']:13} {label:10} {default:.2f} {'pass' if default >= THRESHOLD else 'FAIL':7} "
          f"{strict:.2f} {'pass' if strict >= THRESHOLD else 'FAIL'}")
