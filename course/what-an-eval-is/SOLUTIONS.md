# Solutions: What an eval is

**Easy.** With `random.seed(7)` still in place, 20 trials passed 16 (80%). With the seed line deleted, three runs of 20 trials gave us 13, 11 and 13 passes (65%, 55%, 65%). Yours will differ. Two of the assistant's three replies are right, so with thousands of trials the pass rate settles near 67%. Twenty trials isn't enough to pin it down.

**Medium.** One way:

```python
def assistant(question):
    country = "Spain" if "Spain" in question else "France"
    return random.choice([
        f"Yes, we deliver to {country}. It takes 5 to 8 working days.",
        f"We do ship to {country}! Delivery takes 5 to 8 working days.",
        "Sorry, we only deliver within the UK.",
    ])

CASES = [
    {"name": "spain", "input": "Do you deliver to Spain?",
     "must_say": "5 to 8 working days", "must_not_say": "only deliver within the UK"},
    {"name": "france", "input": "Do you deliver to France?",
     "must_say": "France", "must_not_say": "only deliver within the UK"},
]
```

The runner and the grader don't change. That's the point of keeping the parts separate.

**Hard.** Start the workbench from Parcel's folder (`uv run python -m parcel.web`). The five trials are named "cracked-chair trial 1" to "cracked-chair trial 5".
- The outcome grader reads the end state, shown in its own box on each conversation's page: the hand-offs and the refunds. All five show no hand-off. Trial 5 shows a £50 refund.
- The reply grader reads Parcel's last reply and compares it with the refunds in the end state. Trial 4 says "I have processed a refund of up to £50", and the end state has no refund.

`grade_cracked_chair.py` runs both graders and prints the report from the lesson.
