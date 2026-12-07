"""Lesson: Did it find the right article? One way to do the easy and medium exercises. No model calls.

Easy:   which questions does k=5 rescue, compared with Parcel's k=3, and what does each one cost?
Medium: add the customers' own words to three articles, in a copy of the help centre, and search again.
Run from the retrieval-evals folder:  uv run python solutions/exercises.py > solutions/exercises.txt
"""
import dataclasses
import sys
from pathlib import Path

HERE = Path(__file__).parent.parent
sys.path.insert(0, str(HERE / "evals"))
sys.path.insert(0, str(HERE))
from parcel.knowledge import HelpCentre, default_help_centre  # noqa: E402
from search_labels import LABELS  # noqa: E402
from test_search import MESSAGES, precision_at_k, recall_at_k  # noqa: E402

ANSWERABLE = {key: relevant for key, relevant in LABELS.items() if relevant}


def scores(help_centre, k):
    """Context recall and context relevance over the answerable questions, plus the per-question recall."""
    per_question = {}
    total_recall = total_relevance = 0
    for key, relevant in ANSWERABLE.items():
        found = [hit.article.id for hit in help_centre.search(MESSAGES[key], k=k)]
        per_question[key] = recall_at_k(found, relevant)
        total_recall += per_question[key]
        total_relevance += precision_at_k(found, relevant)
    n = len(ANSWERABLE)
    return total_recall / n, total_relevance / n, per_question


# Easy
today = default_help_centre()
recall3, relevance3, at3 = scores(today, 3)
recall5, relevance5, at5 = scores(today, 5)
print(f"== Easy: k=3 recall {recall3:.0%}, relevance {relevance3:.0%};  k=5 recall {recall5:.0%}, relevance {relevance5:.0%}")
for key in ANSWERABLE:
    if at5[key] > at3[key]:
        found = [hit.article.id for hit in today.search(MESSAGES[key], k=5)]
        print(f"  rescued: {key[0]} msg {key[1]} {MESSAGES[key]!r}\n           wanted {sorted(ANSWERABLE[key])}, top 5 {found}")

# Medium: the customers' words, added to the end of each article's text in a copy.
EXTRA_WORDS = {
    "KB-105": "When will I get my money back? Money back.",   # c017 "When will I get my money back?"
    "KB-106": "Warranty. Smoking, sparks, burnt.",           # c040 warranty, c077 smoking, c078 sparked and burnt
    "KB-112": "Speak to a human.",                           # c082 "get me a human"
}
changed = HelpCentre([dataclasses.replace(a, text=a.text + "\n\n" + EXTRA_WORDS[a.id]) if a.id in EXTRA_WORDS else a
                      for a in today.articles])
recall_new, relevance_new, at_new = scores(changed, 3)
print(f"\n== Medium: k=3 recall {recall3:.0%} -> {recall_new:.0%}, relevance {relevance3:.0%} -> {relevance_new:.0%}")
for key in ANSWERABLE:
    if at_new[key] != at3[key]:
        word = "better" if at_new[key] > at3[key] else "WORSE"
        print(f"  {word}: {key[0]} msg {key[1]} {MESSAGES[key][:70]!r}  recall {at3[key]:.0%} -> {at_new[key]:.0%}")

# Hard: three new questions that should find KB-108 (Changing your delivery address) without the word "address".
NEW_QUESTIONS = ["I've moved house, can my order go to my new home instead?",
                 "Can I change where my parcel is delivered? HL-10232",
                 "I'll be away next week, can you send my order to my work instead?"]
print("\n== Hard: new questions labelled KB-108")
for question in NEW_QUESTIONS:
    found = [hit.article.id for hit in today.search(question, k=3)]
    print(f"  {question!r}\n      top 3 {found}  ->  {'found' if 'KB-108' in found else 'missed'}")
