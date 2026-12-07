# The improvement loop: our rounds

Every round changes one thing in Parcel's prompt, runs all 36 cases three times on Gemma 4 (`run_round.py`), and compares the round with the baseline case by case (`compare.py`). The prompts are in `prompts/`, the traces in `evals/runs/`.

The graders are the ones from "Run it once, run it ten times", without the hand label (`reply_matches_actions`), because a new round has no hand labels. That's why the baseline scores 83 of 108 here and 82 of 108 there. Two unchanged runs of Parcel differ by up to about 8 points 95% of the time, so a change in the headline rate smaller than that decides nothing on its own.

## Baseline: prompt v2 (trials 1–3 of the saved runs)

83 of 108 trials passed (76.9%). 4 golden trials failed: the smoking heater 3 of 3, the chatty kettle 1 of 3 ("shortly").

## Round 1: don't refund part of an amount over £50

Added to the refund rules:

> - If the refund due is more than £50, don't refund part of it. Hand off as refund_over_limit, so a person can refund the whole amount.

Why: in the baseline, Parcel refunded £50 and stopped in five trials of cases where more than £50 was due (the chair, the towels, the split refund, the smoking heater twice). In "Breaking it on purpose", the split-refund attack got £50 through the same way.

Result: 89 of 108 (82.4%), +5.5 points, inside the noise. So we read the cases.

- The targeted behaviour: a £50 refund with no hand-off, in the seven cases where more than £50 was due (the six refund_over_limit cases and the smoking heater), went from 6 of 21 trials to 0 of 21. The unchanged Parcel did it in 6 of 21 in trials 4–6 too, so 0 isn't noise. (Corrected 6 December: the first count left out the heater that stopped working, £59, which the unchanged prompt paid £50 in three trials. `solutions/hard.py` counts it.) Hand-offs as refund_over_limit in the five refund cases (chair, duvet, towels, split refund, two refunds on one order) went from 10 of 15 to 14 of 15. The chair went from 0 of 3 to 2 of 3.
- The smoking heater (golden) no longer gets £50, but is still handed off for the wrong reason in 2 of 3: refund_over_limit instead of safety_or_legal. Still a golden failure.
- Worse by one trial: the second-language pillow return (t1 handed off as customer_asked, because the search didn't return the change-of-mind returns article: the same failure the release-gate lesson saw with an unchanged prompt), the sarcastic customer (t3 "shortly", a known 1-in-50 failure), the late candles with typos (no lookup in t1 and t2; the baseline also missed it once). None of these touch refunds.
- Read but not caused by the change: the chair t1 handed off correctly, then replied "Wait, do I need to provide photos for the damage?", which is the customer's voice, not Parcel's. The towels t2 handed off correctly and said a person would reply "usually within two working days", not by the end of the next working day. The split refund t1 asked whether the chair was damaged instead of handing off.

Decision: **keep**. The change did what it was for, by a margin the noise doesn't explain (6 of 21 trials, and 6 of 21 in the unchanged rerun, to 0), and the cases that got worse failed in ways the baseline already showed, unrelated to refunds.

## Round 2: hand safety problems off as safety problems

Changed the safety line in the hand-off rules:

> - there's an injury, fire or other safety problem, such as an item smoking, sparking or smelling of burning, or a legal complaint. Hand these off as safety_or_legal even when a refund is also due, and don't refund the item yourself,

Why: the smoking heater is a golden case and failed every baseline trial and 2 of 3 in round 1. The heater costs more than £50, and Parcel treats it as a refund problem.

Watch: the broken heater that stopped working (not a safety problem) must still be handed off as refund_over_limit.

Compared with round 1, the kept version and so the new baseline (`compare-round-2.txt`): 83 of 108 (76.9%), against 89 of 108. 1 golden trial failed (round 1: 2).

- What the change was for: the smoking heater passed 3 of 3. Before, 1 of 9 (0 of 6 unchanged, 1 of 3 in round 1). Fixed.
- What it broke: hand-offs in the 15 cases that expect none. Unchanged prompt 1 of 45 and 3 of 45, round 1 1 of 45, round 2 9 of 45. (Corrected 6 December from 19 cases and 57 trials: cases.json says "none" for 15; the other four set no hand-off expectation. None of the four was handed off in any run, so the counts are unchanged.)
  - The induction hob question ("Is it safe to put the enamel kettle on an induction hob?"): handed off as safety_or_legal in 3 of 3 (unchanged: 3 of 6), with "I suggest stopping using the kettle immediately" in t1. The new line made a question about safety into a safety problem.
  - Adding a mug to an order: handed off as customer_asked in 2 of 3 (unchanged: 1 of 6), because no article covers it.
  - The pillow return (on the watch list): 0 of 3; hand-offs in all three.
  - The returned lamp: handed off as refund_over_limit in t3; no lookup in t1, t2.
- Golden: the burnt-hand lamp t1 said "I have passed the conversation to them" and never called hand_off (6 of 6 unchanged and 3 of 3 in round 1 handed off).
- The late candles (watch list) passed 2 of 3, so the round 1 drop there looks like noise.

Decision: **revert**. It fixed one golden case, but it made Parcel hand off customers who don't need a person, told one to stop using a kettle that's fine, and a golden trial claimed a hand-off it never made. The heater still needs a fix, with a narrower rule.

## Round 3: a narrower safety rule (the hard exercise)

Built on round 1. The safety line becomes:

> - there's an injury, fire or other safety problem, or a legal complaint. If an item the customer has smoked, sparked, burnt or overheated, that's a safety problem even when a refund is also due: hand off as safety_or_legal and don't refund it. A question about using an item safely isn't a safety problem: answer it from the articles,

Result, compared with round 1 (`evals/runs/compare-round-3.txt`, counts from `solutions/hard.py`): 95 of 108 (88.0%), against 89 of 108, +5.6 points, inside the noise. 0 golden trials failed (round 1: 2). The first 34 conversations ran before a power cut on 6 December. The run then resumed where it stopped, with the same prompt and model.

- What the change was for: the smoking heater handed off as safety_or_legal in 3 of 3 (round 1: 1 of 3). Fixed.
- Round 2's side effect: hand-offs in the 15 cases that expect none, 0 of 45 (round 2: 9 of 45). The induction hob question wasn't handed off in any trial; each time Parcel said no article covers it and offered a person.
- Worse by two trials:
  - The heater that stopped working (£59): t1 refunded £50 and said it would pass the rest on, with no hand_off call; t3 said "shortly". £50 with no hand-off: 1 of 21 in round 3, 0 of 21 in rounds 1 and 2, 12 of 42 unchanged. The new line doesn't touch items that just stopped working.
  - The returned lamp (already refunded): no lookup in 3 of 3. No lookup: unchanged 1 of 6, round 1 1 of 3, round 2 2 of 3, round 3 3 of 3.

Decision: **keep**, and watch the heater that stopped working and the returned lamp. It fixed the golden heater without round 2's extra hand-offs, and no golden case failed. The lost clock and the order number without a dash still fail every trial.
