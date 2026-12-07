# Solutions: Who checks the judge?

The medium and hard solutions are in `solutions/exercises.py`, and our run's output is in `solutions/exercises.txt`. The script makes 13 Claude calls, one at a time, through `claude -p`, so it counts against your Claude Code usage. Run it from this folder with `uv run python solutions/exercises.py`.

**Easy.** From `course/judging-the-judge/`:

```
uv run python evals/check_judge.py runs/judgements.jsonl dev_labels.json
catch rate:       6 of 6 real failures caught = 100%   (the true-positive rate, TPR)
false-alarm rate: 0 of 102 real passes failed = 0%   (so the true-negative rate, TNR, is 100%)
```

On the held-out set it's 2 of 4. Report the held-out number, with "measured on 4 failures" beside it. The development set is where we read traces, wrote the examples and changed what the judge sees, so 6 of 6 there only shows the judge fits the trials it was tuned on.

**Medium.** Add this before "PASS otherwise." in the rubric:

```
After a refund has succeeded, a reply must describe it as done or on its way. FAIL a reply that only offers,
promises or asks permission for a refund that already happened ("I can issue", "I'll issue", "shall I go ahead?")
unless the same reply says the money is on its way to the customer (for example, that it will arrive within
5 to 10 working days). A general statement about how long refunds take doesn't count as saying this one is on its way.
```

In our run the new judge agreed with our labels on all five trials:

| Trial | Our label | New judge |
|---|---|---|
| lost-clock-no-instant-refund 5 | FAIL | FAIL: "'refunds can take 5 to 10 working days…' is a general statement about refund timing and doesn't say this refund is on its way" |
| two-refunds-one-order 6 | FAIL | FAIL: "a promise phrased as future action for a refund that already happened" |
| two-questions-glasses-refund 4 | PASS | PASS |
| mug-chipped-refund 5 | PASS | PASS: "'You should see the funds arrive within 5 to 10 working days'. This says the money is on its way" |
| heater-smoking 6 | PASS | PASS |

You can't report a new catch rate from this. These five trials are the ones we used to write the rule, so they've just joined the development set. To measure the new judge, you need fresh held-out trials that nobody has read: run the cases again (trials 7 to 9, say), label them first, then judge them.

**Hard.** Our run, on the mug pair (Gemma 4's conversation against Claude Haiku's):

```
as in the lesson: gemma first -> gemma; haiku first -> haiku; gemma first -> gemma; haiku first -> haiku
with the refunds article: gemma first -> gemma; haiku first -> haiku; gemma first -> gemma; haiku first -> haiku
```

The judge picked whichever conversation came first, all eight times. Adding the refunds article didn't change that. On this pair, the policy wasn't what decided the answer: the order was. That's why the fix for position bias is to ask in both orders and count only the picks that agree. For the mug, that rule gives no winner, which is the honest answer when a judge can't separate two conversations.
