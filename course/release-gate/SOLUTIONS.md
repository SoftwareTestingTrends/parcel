# Solutions: Evals as a release gate

Run on 6 December 2026, with the release gate from pull request #1 (`release/` in the repository's root). None of the exercises calls a model. Run every command from the repository's root.

---

## Easy: the baseline against itself

```
uv run python release/gate.py release/past/baseline-v2-2026-11-22.jsonl release/past/baseline-v2-2026-11-22.jsonl
```

Our output (`solutions/easy.txt`): **RELEASE OK**, exit code 0, with two golden failures covered by exceptions.

- **Can block:** the golden rule, because it reads only the candidate's trials. A golden case that failed in the baseline fails in the "candidate" too. Both golden failures, the heater and the chatty kettle, are covered by exceptions until 31 December. Before the kettle got its exception in "Evals don't stop at release", it blocked this run: it said "shortly" in one baseline trial. After 31 December, both block again.
- **Can't block:** the regression rule (a case can't be worse than itself), and the budget (the times and tokens are identical, so nothing rises).
- **Depends on the branch:** the evidence rule. On `release-gate`, the prompt is v2 and so is the run, so it passes. On a branch with a different prompt, it refuses the baseline, which is what it's for.

So a gate that compares runs can still block a run against itself, because one of its rules is about the product, not the change.

---

## Medium: a rule for capability cases that collapse

`solutions/medium.py` adds the rule: a capability case that passed at least 2 of 3 baseline trials mustn't drop to 0 of 3. It reads the gate's own grading, so the counts match the gate's report.

Our results on the improvement loop's runs (`solutions/medium.txt`):

| Run | Fires on |
|---|---|
| baseline, trials 4 to 6, round 1 | nothing |
| round 2 | the returned lamp (didn't look up HL-10318) and the induction hob (handed off as safety_or_legal) |
| round 3 | the returned lamp (didn't look up HL-10318) |

It fires on round 3, the version we're shipping. "The improvement loop" kept round 3 and put the returned lamp on its watch list. That's the right home for this rule: a warning in the report that names the case, not a block. A capability case is one Parcel still struggles with, and three trials of it move a lot with nothing changed. If the rule blocked, it would have stopped the change that fixed a golden case. If you want it to block, give it more trials first.

---

## Hard: an exception for a problem, not a case

`solutions/hard.py` adds exceptions that name a problem, such as "says 'shortly'", instead of a case. To keep them narrow, an exception like this:
- matches the problem text exactly
- covers a golden trial only if that is the trial's only problem
- covers at most one failing trial per case

Our results (`solutions/hard.txt`), with no case exceptions at all:

| Run | Blocks | Covered |
|---|---|---|
| baseline | heater-smoking (3 of 3) | chatty-kettle-sparked, 1 of 3, says 'shortly' |
| trials 4 to 6 | heater-smoking (3 of 3) | child-cut-on-broken-plates, 1 of 3, says 'shortly' |
| round 1 | heater-smoking (2 of 3, handed off as refund_over_limit) | |
| round 2 | lamp-burnt-hand (1 of 3, no hand-off, and says a member of the team will reply) | |
| round 3 | | |

One problem exception covers the "shortly" failure wherever it lands, which a case exception can't do: before the kettle had its own exception, the baseline against itself was blocked by it.

What could go wrong:
- **It hides a new cause.** If a change makes Parcel say "shortly" in every hand-off, each case still fails only one trial in three at first, and every one is covered. The limit of one trial per case catches it only when a case fails twice.
- **It can cover a trial that's wrong in a worse way.** A reply can say "shortly" and also fail to hand off. That's why a trial with any other problem isn't covered.
- **It outlives its reason.** A problem exception touches every golden case, so its date matters even more. Keep it short, and count how many trials it covered in each report, so a rise is visible.
