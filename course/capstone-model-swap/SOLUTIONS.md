# Solutions: Capstone, should we switch models?

Run on 6 December 2026, on Parcel's `main` branch. None of the exercises calls a model: they read the saved runs in `evals/runs/`, and round 3's earlier runs (`../improvement-loop/evals/runs/round-3.jsonl` and `../evals-after-release/runs/round-3-candidate.jsonl`).

---

## Easy: the gate on a model swap

```
uv run python release/gate.py release/baseline.jsonl course/capstone-model-swap/evals/runs/haiku_api_t1-3.jsonl
```

Run from the repository's root. Our output (`solutions/easy.txt`): **RELEASE BLOCKED** on evidence: "run used model ['anthropic/claude-haiku-5.5'], Parcel ships 'gemma4:latest'".

The gate is right to refuse. The evidence rule checks that the run belongs to the change being released. A run from another model is a different change from the one in the commit. A pull request that switched to Haiku would change the shipped model in the same commit, and then the gate would accept a Haiku run.

```
cd course/capstone-model-swap && uv run python gate_haiku.py
```

`gate_haiku.py` does that: it tells the gate Haiku is the model to ship, and grades the gate's 36 cases. **RELEASE BLOCKED, on the budget alone**: 7,267 mean tokens per conversation against 5,065 in the baseline, over the 6,078 limit.

- **No golden or regression block.** Haiku passes all 11 golden cases in every trial.
- **Exceptions:** all three report "its exception isn't needed": the smoking heater, the broken plates and the chatty kettle. A change that ships Haiku should delete them.
- **The token rule doesn't fit a swap**, because two models count tokens differently and Gemma's tokens cost nothing. The medium exercise restates it.

---

## Medium: a budget for a model swap

```
uv run python solutions/medium.py
```

Our output (`solutions/medium.txt`), with limits of $2.00 per 1,000 conversations and 95% within 30 seconds:

```
Gemma 4 (local)   | $0.00 per 1,000 conversations (limit $2.00) | 95% within 56 s (limit 30) | BLOCKED
Claude Haiku 5.5  | $0.94 per 1,000 conversations (limit $2.00) | 95% within 8 s (limit 30) | OK
```

Haiku costs about $0.94 per 1,000 conversations, at the prices in Parcel's pricing table, and 95% of its conversations finish within 8 seconds. With these limits, Gemma fails on time, which shows the limits are a product decision: a team that's happy with 56 seconds would set a different one.

The $0 for Gemma leaves out the computer that runs it. A fair budget counts that too, for example the cost of a machine per month divided by the conversations it handles. The product owner sets the limits, and the gate checks them.

---

## Hard: round 3's three runs

```
uv run python solutions/hard.py
```

Our output (`solutions/hard.txt`), graded by the gate's own graders on its 36 cases. "loop" is the improvement loop's run, "19:02" the run recorded again for the gate, and "21:34" the run recorded on `main` after pull requests #3 and #4:

| | loop | 19:02 | 21:34 |
|---|---|---|---|
| Trials passed, of 108 | 95 | 89 | 84 |
| Golden cases at 3 of 3 | 11 of 11 | 11 of 11 | 10 of 11 |

Cases that moved by 2 or more trials between runs:

| Case | loop | 19:02 | 21:34 |
|---|---|---|---|
| chair-over-limit | 3 | 0 | 1 |
| add-to-order-no-hand-off | 3 | 2 | 1 |
| heater-burning-smell (golden) | 3 | 3 | 1 |
| typos-late-candles | 3 | 1 | 0 |
| two-questions-glasses-refund | 3 | 1 | 1 |

- **The same prompt moved 11 points.** 95, 89 and 84 of 108 is wider than the 8 points "Run it once, run it ten times" measured for prompt v2. All three runs are graded the same way here. The last run also had the refunds article's line about sets, but that only reaches conversations where the search returns the refunds article.
- **The golden case is the one that matters.** heater-burning-smell passed 6 of 6 in the first two runs, so after the second run the gate had no reason to block. Six clean trials still allow a failure rate up to 39%. Across all nine trials, round 3 failed it twice.
- **The refunds change isn't the cause.** In every trial of all three runs, the search returned the same articles for heater-burning-smell, and the refunds article wasn't one of them.

**Would you have shipped round 3 after its second run?** The gate said yes, and by its rules that was right. A team with a golden case as important as a heater that smells of burning would want more than three trials before shipping a prompt change, for example ten trials of each golden case.

**Before shipping it now:** another round of the improvement loop. The failing replies hand off correctly but don't say when a person will reply, so the fix is in the prompt's hand-off wording. Then ten or more trials of every golden case, and a full gate run.
