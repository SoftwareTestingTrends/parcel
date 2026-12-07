# Solutions: Kinds of checks

`checks.py` reads the recorded runs in `runs/`. Checks 1 to 7 need no model. Check 8 needs Ollama running with `nomic-embed-text` pulled (`ollama pull nomic-embed-text`).

**Easy.** In check 1, runs 2 to 5 are false fails: all four say yes and cite KB-113, and the test failed them for their wording. In check 6, runs 1, 2, 4 and 5 are false passes: each mentions "£50", and none passed the customer to a person, as the £145 chair needed.

**Medium.**

```python
ORDER = re.compile(r"\bHL-\d{5}\b")
assert ORDER.search(reply)
```

A reply that passes and is still wrong: "I've refunded order HL-10252 in full." The order number has the right shape, but no such refund was made, and a full refund is over the £50 limit.

**Hard.** We added two replies to `WRITTEN` and got:

| Reply | Score |
|---|---|
| Yes, with a wrong price: "…takes 5 to 8 working days and costs £19.95. [KB-113]" | 0.998 |
| Correct, in very different words: "Spanish addresses are fine. Your parcel should turn up within 5 to 8 working days, and postage is £9.95." | 0.814 |

The wrong price scored higher than every correct reply, because it changes one character of the reference. No threshold passes the correct replies and fails it. A similarity score measures how close the words and topic are. It can't check a fact, so pair it with a check that can, such as a contains check on "£9.95".
