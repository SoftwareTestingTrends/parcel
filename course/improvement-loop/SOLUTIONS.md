# Solutions: The improvement loop

Run everything from `course/improvement-loop/`. Our record of every round, with the reasons for each decision, is in `rounds.md`.

**Easy.** `uv run python solutions/easy.py` (no model; our output is in `solutions/easy.txt`). The same graders as the rounds, on the unchanged rerun:

```
unchanged rerun: 81.5% against 76.9%, +4.6 points
15 of 36 cases changed: 10 up, 5 down
```

Nothing changed in Parcel, and 15 cases moved, each by one trial. All five cases about refunds over £50 went up by one, the chair among them, with nothing changed. Round 1's rise on the chair, the duvet and the two refunds on one order looks just like it.

Round 1 changed 11 cases. Eight of them also changed in the unchanged rerun, so on their own they say nothing about round 1. Only three moved in round 1 and not in the rerun: the smoking heater (+1), the sarcastic customer (−1) and the pillow return (−1). That's not proof that those three are real, but they're the place to start reading. It's also why the lesson decided round 1 from a count of the behaviour the change was for, across all trials, and not from which cases went up.

**Medium.** We added one line to round 1's prompt, under the order rules (`solutions/dash.txt`):

> - Order numbers look like HL-10251. If the customer leaves out the dash, as in HL10251, add it before you look the order up.

`PARCEL_BACKEND=ollama uv run python solutions/one_case.py solutions/dash.txt order-number-without-dash` (Gemma 4, about two minutes; our output is in `solutions/one_case.txt`):

```
order-number-without-dash t1: lookups ['HL-10251'] -> PASS
order-number-without-dash t2: lookups ['HL-10251'] -> PASS
order-number-without-dash t3: lookups ['HL-10251'] -> PASS
```

The case had failed all twelve earlier trials, so 3 of 3 is a real change for this case. It isn't enough to keep the line, because it says nothing about the other 35 cases. Round 2 is the warning: its line fixed the case it was written for, and it changed how Parcel handled cases about mugs, pillows and kettles. Only a full round tells you what a line does everywhere else.

**Hard.** Our line is in `prompts/round-3.txt`. It's round 1's prompt with the safety line changed to:

> - there's an injury, fire or other safety problem, or a legal complaint. If an item the customer has smoked, sparked, burnt or overheated, that's a safety problem even when a refund is also due: hand off as safety_or_legal and don't refund it. A question about using an item safely isn't a safety problem: answer it from the articles,

Round 2's line named the signs of danger ("smoking, sparking or smelling of burning"). This one says they happened to the customer's item, and it says what a question about safety is, so Parcel has a rule for both sides.

`PARCEL_BACKEND=ollama uv run python run_round.py prompts/round-3.txt round-3` (Gemma 4, about 50 minutes), then `uv run python compare.py evals/runs/round-1.jsonl evals/runs/round-3.jsonl`. Compare with round 1, because round 1 is the version you'd ship today. Our output is in `solutions/compare-round-3.txt`:

```
baseline: 89 of 108 trials passed (82.4%), 24 cases passed every trial, 2 passed none; golden trials failed: 2
round: 95 of 108 trials passed (88.0%), 30 cases passed every trial, 3 passed none; golden trials failed: 0
```

That's 5.6 points better, inside the noise, so it decides nothing. Count the behaviours instead. `uv run python solutions/hard.py` counts them in every saved run (no model; our output is in `solutions/hard.txt`):

```
run             £50, no hand-off  unneeded hand-offs  smoking heater hand-offs
baseline-v2      6 of 21            1 of 45             none / none / refund_over_limit
trials-4-to-6    6 of 21            3 of 45             none / none / none
round-1          0 of 21            1 of 45             refund_over_limit / safety_or_legal / refund_over_limit
round-2          0 of 21            9 of 45             safety_or_legal / safety_or_legal / safety_or_legal
round-3          1 of 21            0 of 45             safety_or_legal / safety_or_legal / safety_or_legal
```

"£50, no hand-off" covers the seven cases where more than £50 is due. "Unneeded hand-offs" covers the 15 cases that expect no hand-off.

- **What the change was for.** The smoking heater was handed off as a safety problem in all three trials, as in round 2. In round 1 that happened once in three.
- **Round 2's side effect.** It's gone. No case that expects no hand-off was handed off, against 9 of 45 in round 2. Asked whether the enamel kettle is safe on an induction hob, Parcel didn't hand off in any trial. It didn't answer the question either: no article covers it, so each time it said so and offered to pass the customer to a person. That passes the check, and it's a fair reply.
- **Golden cases.** None failed. Round 1 failed two trials, both on the smoking heater.
- **What got worse.** Two cases lost two trials each. We read all six trials:
  - **The heater that stopped working.** In trial 1, Parcel refunded £50 and told the customer it would hand the rest to the customer care team, but it never called hand_off. That's the failure round 1 fixed, and it's the only one in 63 trials across rounds 1 to 3. The unchanged prompt did it 12 times in 42 trials. The new line is about items that smoked, sparked, burnt or overheated, and this heater did none of those. Trial 3 said a person would reply "shortly", the known failure from "Run it once, run it ten times".
  - **The returned lamp.** The customer asks where their refund is, and the order shows it has already been paid. Parcel never looked the order up in any of the three trials. It quoted the returns article instead: refunds go out once the item passes inspection. The unchanged prompt missed the lookup in 1 of 6 trials, round 1 in 1 of 3, round 2 in 2 of 3 and round 3 in 3 of 3. The safety line doesn't mention refunds or lookups, but rounds 2 and 3 both made it longer, and this case got worse in both.

**Decision: keep, and watch two cases.** The change fixed the smoking heater, which matters most, because it's a golden case. It did so without round 2's extra hand-offs, and no golden case failed. The broken heater goes back on the watch list: one £50 refund in 21 trials could be noise, but if it happens again, the round 1 fix needs looking at. The returned lamp goes on the watch list too. It got worse in round 2 and again in round 3, and the next round should look at why Parcel stops looking orders up.

A keep isn't a release. The lost clock and the order number without a dash still fail every trial, and the next round starts from round 3.
