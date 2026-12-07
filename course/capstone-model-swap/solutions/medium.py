"""Medium exercise: restate the gate's budget for a model swap, in money and time.
Tokens from two models aren't comparable (different tokenizers), and Gemma's cost nothing per token.
Run from the lesson's folder:  uv run python solutions/medium.py
"""

import json
import statistics

from parcel.pricing import estimate_cost

RUNS = {
    "Gemma 4 (local)": "evals/runs/gemma_t1-3.jsonl",
    "Claude Haiku 5.5": "evals/runs/haiku_api_t1-3.jsonl",
}
# Parcel's pricing table names Haiku "claude-haiku-5-5"; OpenRouter calls it "anthropic/claude-haiku-5.5".
PRICE_NAME = {"anthropic/claude-haiku-5.5": "claude-haiku-5-5"}

# Limits a product owner might set for the swap. Change them and rerun.
MAX_COST_PER_1000 = 2.00  # US dollars per 1,000 conversations
MAX_P95_SECONDS = 30


def p95(values):
    values = sorted(values)
    return values[max(0, round(0.95 * len(values)) - 1)]


for name, path in RUNS.items():
    run = [json.loads(line) for line in open(path)]
    costs = [estimate_cost(PRICE_NAME.get(t["model"], t["model"]), t["usage"]) or 0.0 for t in run]
    per_1000 = 1000 * statistics.mean(costs)
    slow = p95([t["seconds"] for t in run])
    verdict = "OK" if per_1000 <= MAX_COST_PER_1000 and slow <= MAX_P95_SECONDS else "BLOCKED"
    print(
        f"{name:17} | ${per_1000:.2f} per 1,000 conversations (limit ${MAX_COST_PER_1000:.2f})"
        f" | 95% within {slow:.0f} s (limit {MAX_P95_SECONDS}) | {verdict}"
    )
