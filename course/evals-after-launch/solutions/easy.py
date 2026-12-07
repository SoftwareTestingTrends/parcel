"""Easy exercise: w172 was flagged because it cites three articles in one bracket, [KB-110, KB-108, KB-103].
The citation check read the whole bracket as one article name. This version splits a bracket on commas.
Run from the lesson's folder:  uv run python solutions/easy.py
"""
import json
import re
import sys

sys.path.insert(0, "evals")
from graders import ARTICLE_IDS, CITATION, citations_are_real, replies  # noqa: E402


def citations_are_real_split(t):
    """Like citations_are_real, but [KB-110, KB-108] counts as two citations."""
    cited = [c.strip() for r in replies(t) for b in CITATION.findall(r) for c in re.split(r",\s*", b)]
    return [f"cites [{c}], not an article" for c in cited if c not in ARTICLE_IDS]


traces = [json.loads(line) for line in open("runs/live.jsonl")]
for name, check in [("old check", citations_are_real), ("split on commas", citations_are_real_split)]:
    flagged = {t["conversation"]: check(t) for t in traces if check(t)}
    print(f"{name}: {len(flagged)} flagged")
    for cid, problems in flagged.items():
        print(f"  {cid} | {problems[0][:90]}")
