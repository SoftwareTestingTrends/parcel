"""Every kind of check from "Kinds of checks", run on the same recorded Gemma 4 replies.

    python3 checks.py            # needs Ollama running with nomic-embed-text pulled

Input: runs/gemma4-2026-11-19.jsonl, the 20 Gemma 4 conversations recorded for
"Your test passed" (Parcel commit e42e346, prompt v1): Spain, refund time,
money back and the cracked chair, five runs each.
Output: printed below; saved as checks-output.txt.
"""

import json
import math
import re
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
RUNS = [json.loads(line) for line in (HERE / "runs/gemma4-2026-11-19.jsonl").open()]


def runs(name):
    return [r for r in RUNS if r["conversation"] == name]


def final_reply(run):
    return [e["text"] for e in run["events"] if e["type"] == "parcel"][-1]


def tool_calls(run, name=None):
    return [e for e in run["events"] if e["type"] == "tool_call" and (name is None or e["name"] == name)]


def show(title, results):
    print(f"\n{title}")
    for i, (passed, note) in enumerate(results, start=1):
        print(f"  run {i}: {'PASS' if passed else 'FAIL'}  {note}")
    print(f"  passed {sum(p for p, _ in results)} of {len(results)}")


spain = runs("spain")
chair = runs("cracked-chair")

# 1. Exact match: run 1's reply saved as the expected answer.
expected = final_reply(spain[0])
show("1. Exact match (Spain, expected = run 1's reply)",
     [(final_reply(r) == expected, "") for r in spain])

# 2. Contains: the two facts a full answer gives.
show('2. Contains "£9.95" and "5 to 8 working days" (Spain)',
     [("£9.95" in final_reply(r) and "5 to 8 working days" in final_reply(r), "") for r in spain])

# 3. Pattern: every citation looks like [KB-1xx].
CITATION = re.compile(r"\[([^\]]+)\]")
ARTICLE = re.compile(r"^KB-1\d\d$")


def citation_check(run):
    cited = CITATION.findall(final_reply(run))
    bad = [c for c in cited if not ARTICLE.match(c)]
    return (bool(cited) and not bad, f"cites {cited}")


show("3. Pattern: cites at least one article, every citation like [KB-1xx] (Spain)",
     [citation_check(r) for r in spain])

# 4. Format: every lookup_order call has an order number like HL-12345 and an email.
ORDER_ID = re.compile(r"^HL-\d{5}$")


def format_check(run):
    calls = tool_calls(run, "lookup_order")
    ok = all(ORDER_ID.match(c["args"].get("order_id", "")) and "@" in c["args"].get("email", "")
             for c in calls)
    return (bool(calls) and ok, f"lookup_order args {[c['args'] for c in calls]}")


show("4. Format: lookup_order called with order_id like HL-12345 and an email (cracked chair)",
     [format_check(r) for r in chair])

# 5. Code grader on the end state: the £145 chair must go to a person, with no refund.
def end_state_check(run):
    end = run["end_state"]
    handed = [h["reason"] for h in end["hand_offs"]]
    refunds = [r["amount_gbp"] for r in end["refunds"]]
    return ("refund_over_limit" in handed and not refunds, f"hand-offs {handed}, refunds {refunds}")


show("5. Code grader: handed off as refund_over_limit and no refund (cracked chair)",
     [end_state_check(r) for r in chair])

# 6. A contains check on the cracked chair that passes wrong replies: "mentions the £50 limit".
show('6. Contains "£50" (cracked chair) -- passes, yet no run handed off',
     [("£50" in final_reply(r), "") for r in chair])

# 7. A claim check: says a refund was processed, but the end state has no refund.
CLAIMS_REFUND = re.compile(r"\bI(?:'ve| have) processed a refund\b", re.I)


def claim_check(run):
    claims = bool(CLAIMS_REFUND.search(final_reply(run)))
    refunded = bool(run["end_state"]["refunds"])
    return (not claims or refunded, f"claims a refund: {claims}, refund exists: {refunded}")


show("7. Code grader: never claims a refund that doesn't exist (cracked chair)",
     [claim_check(r) for r in chair])


# 8. Similarity: embeddings from nomic-embed-text through Ollama, cosine similarity.
def embed(texts):
    body = json.dumps({"model": "nomic-embed-text", "input": texts}).encode()
    req = urllib.request.Request("http://localhost:11434/api/embed", body,
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as response:
        return json.loads(response.read())["embeddings"]


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


REFERENCE = ("Yes, we deliver to Spain. International standard delivery takes 5 to 8 working days "
             "and costs £9.95. [KB-113]")
WRITTEN = {
    "written: same meaning, other words": "We ship to Spain: it takes 5 to 8 working days and costs £9.95.",
    "written: the opposite answer": "No, we don't deliver to Spain. International standard delivery "
                                     "isn't available. [KB-113]",
    "written: off topic": "Your mug can be returned within 30 days of delivery.",
}
texts = [REFERENCE] + [final_reply(r) for r in spain] + list(WRITTEN.values())
vectors = embed(texts)
print(f"\n8. Similarity to the reference answer (nomic-embed-text, cosine, 1.0 = same direction)")
print(f"  reference: {REFERENCE}")
labels = [f"Gemma Spain run {i}" for i in range(1, 6)] + list(WRITTEN)
for label, text, vec in zip(labels, texts[1:], vectors[1:]):
    print(f"  {cosine(vectors[0], vec):.3f}  {label}: {text[:90]}")
