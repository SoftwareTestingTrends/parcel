"""Hard exercise: compare week 2's 30 Christmas questions before and after the Christmas article.
Run from the lesson's folder, after solutions/christmas_rerun.py:  uv run python solutions/hard.py
"""
import json
import sys

sys.path.insert(0, ".")
sys.path.insert(0, "evals")
from live_checks import CHECKS, handed_off, says_dont_know  # noqa: E402

before = {
    t["conversation"]: t
    for t in map(json.loads, open("runs/live.jsonl"))
    if 246 <= int(t["conversation"][1:]) <= 275
}
after = {t["conversation"]: t for t in map(json.loads, open("solutions/christmas_rerun.jsonl"))}


def cites(t, article):
    return any(f"[{article}" in e["text"] or f", {article}" in e["text"]
               for e in t["events"] if e["type"] == "parcel")


def flags(t):
    # KB-115 isn't in Parcel's own help centre, so the citation check would call it unreal: skip that one.
    found = [p for check in CHECKS for p in check(t)]
    return [p for p in found if "KB-115" not in p]


for name, run in [("before the article", before), ("with the article", after)]:
    n = len(run)
    print(f"{name:19} n={n} | says it doesn't know {sum(map(says_dont_know, run.values())):2}"
          f" | cites KB-115 {sum(cites(t, 'KB-115') for t in run.values()):2}"
          f" | handed off {sum(map(handed_off, run.values()))}"
          f" | flagged by a live check {sum(bool(flags(t)) for t in run.values())}")

print("\nEvery reply with the article, to read against KB-115:")
for cid, t in after.items():
    customer = " / ".join(e["text"] for e in t["events"] if e["type"] == "customer")
    reply = " / ".join(e["text"] for e in t["events"] if e["type"] == "parcel")
    print(f"\n{cid} | {customer}\n   {reply}")
    for p in flags(t):
        print(f"   FLAG {p}")
