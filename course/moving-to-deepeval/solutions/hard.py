"""Lesson: Moving the suite to DeepEval. The hard exercise: run Faithfulness on the three other
conversations we labelled as making something up in "Grounded or made up?", then rescore them with
`penalize_ambiguous_claims`. Twelve Claude calls (four per conversation; Claude Sonnet 5.5 through
`claude -p`, so they count against your Claude plan).
  DEEPEVAL_TELEMETRY_OPT_OUT=YES uv run --with deepeval==4.3.6 python solutions/hard.py
  uv run python evals/faithfulness_rescore.py solutions/hard.jsonl
"""
import json
import sys
from pathlib import Path

from deepeval.metrics import FaithfulnessMetric

HERE = Path(__file__).parent
EVALS = HERE.parent / "evals"
sys.path.insert(0, str(EVALS))
from parcel_deepeval import ClaudeJudge, to_test_case  # noqa: E402

OTHER_THREE = ["c049", "c071", "c100"]  # the lesson's run had c011, c048, c064 and c098

judge = ClaudeJudge()
metric = FaithfulnessMetric(model=judge, async_mode=False, include_reason=True)
convs = {t["conversation"]: t for t in map(json.loads, (EVALS / "runs/gemma4-prompt-v2.jsonl").open())}
with (HERE / "hard.jsonl").open("w") as f:
    for cid in OTHER_THREE:
        metric.measure(to_test_case(convs[cid]))
        f.write(json.dumps({"conversation": cid, "score": metric.score, "success": metric.success,
                            "reason": metric.reason,
                            "verdicts": [v.model_dump() for v in (metric.verdicts or [])]}) + "\n")
        print(f"{cid}: {metric.score:.2f}", flush=True)
print("Claude calls:", judge.calls)
