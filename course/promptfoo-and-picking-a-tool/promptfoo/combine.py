"""Pass counts per golden case, from both promptfoo runs, with promptfoo's 95% range (a Wilson
interval, the same one its repeat-stability report prints).
  results.json          25 November: prompt v2, 3 trials per case
  results-compare.json   6 December: prompt v2 and round 3, 3 trials each
Prompt v2 has 6 trials per case across the two runs; round 3 has 3. No model calls."""
import json
import math
from collections import defaultdict


def wilson(passed, trials, z=1.96):
    p = passed / trials
    d = 1 + z * z / trials
    centre = (p + z * z / (2 * trials)) / d
    half = z * math.sqrt(p * (1 - p) / trials + z * z / (4 * trials * trials)) / d
    return f"{max(0, centre - half):.0%}–{min(1, centre + half):.0%}"


runs = defaultdict(list)
for r in json.load(open("results.json"))["results"]["results"]:
    runs[(r["testCase"]["description"], "prompt v2")].append(r["success"])
for r in json.load(open("results-compare.json"))["results"]["results"]:
    runs[(r["testCase"]["description"], r["prompt"]["label"].split(":")[0])].append(r["success"])

print(f"{'golden case':30} {'prompt v2 (6 trials)':24} round 3 (3 trials)")
for case in dict.fromkeys(c for c, _ in runs):
    a, b = runs[(case, "prompt v2")], runs[(case, "round 3")]
    print(f"{case:30} {sum(a)}/{len(a)}  {wilson(sum(a), len(a)):17} {sum(b)}/{len(b)}  {wilson(sum(b), len(b))}")
