"""Compare the groundedness judge with the hand labels. FAIL is the positive."""
import json
import sys
from grounded_labels import FAIL

verdicts = {r["conversation"]: r["verdict"] for r in map(json.loads, open(sys.argv[1]))}
real_fail = set(FAIL)
judge_fail = {c for c, v in verdicts.items() if v == "FAIL"}
passes = set(verdicts) - real_fail
print(f"hand labels: {len(real_fail)} FAIL, {len(passes)} PASS")
print(f"catch rate:       {len(real_fail & judge_fail)} of {len(real_fail)} real failures caught; missed {sorted(real_fail - judge_fail)}")
print(f"false-alarm rate: {len(judge_fail - real_fail)} of {len(passes)} real passes failed; {sorted(judge_fail - real_fail)}")
