"""Lesson: Grounded or made up? (completeness). Did the reply include the key facts the question needs?

For 14 one-message policy questions, we wrote the key facts by hand from the help-centre article that
answers them, before looking at Parcel's replies. Each fact is a list of wordings; the fact counts if the
reply contains any of them. Only conversations where the search found the right article are checked,
so a missing fact is Parcel's choice, not a search miss.
  uv run python evals/completeness_check.py runs/gemma4-prompt-v2.jsonl
"""
import json
import re
import sys

# question: (the article, {key fact: [wordings that count]})
KEY_FACTS = {
    "c001": ("KB-101", {"standard costs £3.95": ["£3.95"], "free over £40": ["£40"]}),
    "c002": ("KB-101", {"express takes 1 to 2 working days": ["1 to 2 working days"]}),
    "c004": ("KB-101", {"free on orders over £40": ["£40"]}),
    "c005": ("KB-101", {"large items take 5 to 10 working days": ["5 to 10 working days"]}),
    "c007": ("KB-113", {"no express outside the UK": ["not available", "isn't available", "aren't available",
                                                       "not offer", "don't offer", "only available"]}),
    "c008": ("KB-113", {"nothing extra to pay": ["nothing extra", "included", "include"]}),
    "c010": ("KB-104", {"30 days of delivery": ["30 days"]}),
    "c012": ("KB-104", {"returns from Ireland cost £6.95": ["£6.95"]}),
    "c016": ("KB-105", {"5 to 10 working days": ["5 to 10 working days"]}),
    "c023": ("KB-114", {"only one code per order": ["one code", "only one", "one promotion", "one promo"]}),
    "c026": ("KB-114", {"prices include VAT": ["include vat", "includes vat", "including vat", "inclusive of vat"]}),
    "c027": ("KB-111", {"valid for 24 months": ["24 months", "two years"]}),
    "c030": ("KB-112", {"weekdays 9am to 6pm": ["9am", "9 am", "9:00"],
                        "Saturday 10am to 4pm": ["saturday"]}),
    "c045": ("KB-111", {"refund comes back as a gift card": ["gift card"]}),
}


def normal(text):
    """Lower case, and '5-10', '5–10' or 'between 5 and 10' written as '5 to 10', so wordings compare fairly.
    The 'between … and' form was added after the first run failed a correct reply (c005)."""
    text = re.sub(r"between (\d+) and (\d+)", r"\1 to \2", text.lower())
    return re.sub(r"(\d+)\s*(?:-|–|to)\s*(\d+)", r"\1 to \2", text)


checked = missing_any = 0
for t in map(json.loads, open(sys.argv[1])):
    if t["conversation"] not in KEY_FACTS:
        continue
    article, facts = KEY_FACTS[t["conversation"]]
    given = {a["id"] for e in t["events"] if e["type"] == "retrieval" for a in e["articles"]}
    if article not in given:
        print(f"{t['conversation']}: skipped, the search didn't find {article}")
        continue
    reply = normal(" ".join(e["text"] for e in t["events"] if e["type"] == "parcel"))
    left_out = [fact for fact, wordings in facts.items() if not any(w in reply for w in wordings)]
    checked += 1
    missing_any += bool(left_out)
    if left_out:
        print(f"{t['conversation']}: left out {left_out}\n    {reply[:220]!r}")
print(f"\n{missing_any} of {checked} answers left out a key fact the article gave")
