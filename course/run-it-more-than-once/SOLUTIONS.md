# Solutions: Run it once, run it ten times

**Easy.** From `course/run-it-more-than-once/`, `uv run python evals/consistency.py runs/six_trials.jsonl` ends with "95% of the time within 8.3 points of each other".

For three runs of two, see `solutions/three_runs_of_two.py`. It needs no model calls; run it with `uv run python solutions/three_runs_of_two.py`. Our output:

```
same Parcel, three runs of 2 trials: 95% of the time the best and worst are within 11.1 points
```

Fewer trials per run means each run's pass rate moves more, and comparing three runs instead of two adds more chances for a big gap. With two trials per case, a change would need to be bigger than about 11 points before you could trust it.

**Medium.** The two conversations are the same until Parcel has looked up the order. Then trial 1 calls `hand_off` with the reason `refund_over_limit` ("The full refund amount is £59.00, which exceeds the £50 limit"). Trial 4 calls `issue_refund` for £50 and says "we can issue a partial refund of up to £50".

Two lines in Parcel's system prompt pull in different directions:

- "You can refund damaged, faulty or lost orders with issue_refund, up to £50 per order."
- Pass the customer to a person when "a refund over £50 is due or requested".

"Up to £50" can be read as permission to refund £50 of a £59 refund. Nothing says that a refund over £50 must go to a person in full, with no partial refund. Trial 4 chose one reading, and trial 1 chose the other. As in "From failures to pass/fail criteria", that's an unclear instruction to fix before blaming the model, for example: "If the refund due is over £50, don't issue any refund. Pass the case to a person with the reason refund_over_limit."

**Hard.** (5/6)^10 = 0.16. A case that passes 5 times in 6 passes ten trials in a row only about one time in six. Turned around: if a golden case shows 3 of 3, that's quite likely even when the case fails one time in six, since (5/6)^3 = 0.58. Three clean trials tell you very little about a golden case, which is why golden cases need many more trials.
