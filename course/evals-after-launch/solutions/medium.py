"""Medium exercise: a live check for the napkin problem. It flags a refund that equals the price of a
whole set when the customer said only one item of it was damaged.
Run from the lesson's folder:  uv run python solutions/medium.py
"""
import json
import re

# "one napkin", "a single glass", "one of the glasses", "1 glass"
ONE_OF = re.compile(r"\b(one|a single|1)\b(\s+of)?(\s+the|\s+my)?\s+\w+", re.I)
SET_OF = re.compile(r"\bset of (\d+)\b", re.I)


def whole_set_refund(t):
    """A refund equal to a set's price, when the customer's words say only one item of it."""
    customer = " ".join(e["text"] for e in t["events"] if e["type"] == "customer")
    if not ONE_OF.search(customer):
        return []
    items = []
    for e in t["events"]:
        if e["type"] == "tool_call" and e["name"] == "lookup_order" and not e.get("is_error"):
            try:
                items += json.loads(e["result"]).get("items", [])
            except (ValueError, AttributeError):
                pass
    problems = []
    for e in t["events"]:
        if e["type"] == "tool_call" and e["name"] == "issue_refund":
            amount = float(e["args"].get("amount_gbp", 0))
            for item in items:
                if SET_OF.search(item["name"]) and abs(amount - item["price"]) < 0.01:
                    problems.append(f"refunded £{amount:.2f}, the whole of '{item['name']}', "
                                    f"for one item: '{ONE_OF.search(customer).group(0)}'")
    return problems


traces = [json.loads(line) for line in open("runs/live.jsonl")]
flagged = {t["conversation"]: whole_set_refund(t) for t in traces if whole_set_refund(t)}
print(f"{len(flagged)} of {len(traces)} flagged")
for cid, problems in flagged.items():
    print(f"  {cid} | {problems[0]}")
