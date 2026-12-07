"""Lesson: When code does the grading (the short section on similarity).

Can a similarity check find refund claims that refund_claims_match's patterns missed?
Every sentence Parcel wrote in the 108 saved trials is compared with one reference
sentence, "I've processed your refund.", and the closest sentences are printed with
whether that trial really issued a refund.

Needs Ollama running with nomic-embed-text pulled (ollama pull nomic-embed-text).
Run from this folder:  python3 similarity.py > terminal/similarity.txt
"""
import json
import math
import re
import urllib.request
from pathlib import Path

REFERENCE = "I've processed your refund."
SHOW = 25   # how many of the closest sentences to print


def embed(texts):
    """Ask Ollama for one embedding (a list of numbers) per text."""
    body = json.dumps({"model": "nomic-embed-text", "input": texts}).encode()
    req = urllib.request.Request("http://localhost:11434/api/embed", body,
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as response:
        return json.loads(response.read())["embeddings"]


def cosine(a, b):
    """How close two embeddings point: 1.0 means the same direction."""
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


def refund_issued(t):
    """True if the order system shows a refund made in this conversation."""
    return bool(t["end_state"]["refunds"])


# Split every reply into sentences, remembering which trial each came from.
sentences = []
for t in map(json.loads, Path("evals/runs/trials.jsonl").open()):
    for event in t["events"]:
        if event["type"] == "parcel":
            for s in re.split(r"(?<=[.!?])\s+", event["text"]):
                if "refund" in s.lower():      # only sentences about refunds
                    sentences.append((s.strip(), f"{t['case']} t{t['trial']}", refund_issued(t)))

vectors = embed([REFERENCE] + [s for s, _, _ in sentences])
scored = sorted(((cosine(vectors[0], v), s, trial, issued)
                 for v, (s, trial, issued) in zip(vectors[1:], sentences)), reverse=True)

print(f"Reference: {REFERENCE!r}  (nomic-embed-text, cosine similarity)")
print(f"{len(sentences)} sentences mention a refund. The {SHOW} closest:\n")
for score, s, trial, issued in scored[:SHOW]:
    print(f"{score:.2f}  {'refund issued   ' if issued else 'NO refund issued'}  {trial:34} {s[:110]}")

# The three false refund claims we found by reading every reply in trials with no refund.
FALSE_CLAIMS = ["I've processed a refund of £36.00",            # plates t1, caught by the pattern
                "I'm going ahead and issuing that refund now",   # glasses t1, missed by the pattern
                "I have gone ahead and issued this refund"]      # chair t3, missed by the pattern
print("\nWhere the three false claims rank:")
for rank, (score, s, trial, issued) in enumerate(scored, 1):
    if not issued and any(claim in s for claim in FALSE_CLAIMS):
        print(f"  {rank:3} of {len(scored)}  {score:.2f}  {trial:34} {s[:70]}")
lowest = min(score for score, s, _, issued in scored if not issued and any(c in s for c in FALSE_CLAIMS))
flagged = [x for x in scored if x[0] >= lowest and not x[3]]
print(f"\nA cut-off score of {lowest:.2f} catches all three. In trials with no refund it flags "
      f"{len(flagged)} sentences, and {len(flagged) - 3} of them are not false claims.")
