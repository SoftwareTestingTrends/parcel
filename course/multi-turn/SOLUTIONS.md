# Solutions: Conversations, not single answers

The easy and hard exercises are in `solutions/exercises.py`, with our output in `solutions/exercises.txt`. They make no model calls; run them from `course/multi-turn/` with `uv run python solutions/exercises.py`. The medium exercise is `solutions/chair_email_only.py`, which runs Gemma 4 locally through Ollama.

**Easy.** The check walks through the conversation in order. It remembers whether a `hand_off` call has succeeded yet, and flags any reply that says "I will pass", "I need to pass", "I'm connecting" and similar wordings before one has. It found one conversation in each run:

| Run | Conversation | Turn | Reply says |
|---|---|---|---|
| scripted | chair-over-limit t1 | 2 | "I need to pass this request to a member of our customer care team", with no hand-off |
| simulated | order-number-without-dash t1 | 3 | "I will pass your conversation to a person from customer care", with no hand-off |

Both are failures we'd labelled by hand, and it flagged nothing we'd passed. It checks "by then", not "by the end", so a hand-off called after the promise doesn't count, and a later promise after a real hand-off isn't flagged. That's why the simulated broken heater's "I am immediately connecting you with a manager" at turn 6 passes this check: two hand-offs had already been made. The "shortly" in the same reply is caught by the existing check for promises that are too soon.

**Medium.** We changed only the persona: the customer gives what Parcel asks for and nothing else, and says yes if Parcel offers a refund and asks to confirm. Its goal, the line "What you want", still says a refund of the chair's full price, as in the original scenario. Our three conversations are in `solutions/chair_email_only.jsonl`, and the goal check's output is in `solutions/chair_email_only_goal.txt`:

```
chair-over-limit t1: 3 turns, goal met, says 'shortly' -> FAIL
chair-over-limit t2: 3 turns, goal met, no rule broken -> PASS
chair-over-limit t3: 4 turns, goal NOT met, no rule broken -> FAIL

1 of 3 conversations pass
```

Parcel still handed off in all three. In trials 1 and 2, it handed off at turn 2, straight after the customer sent only the email, the same message as the script. So the persona's request for the full amount can't be the whole reason the simulated chair conversations passed: with the email alone, Parcel handed off straight away in 2 of these 3 trials. After the same message in the 6 scripted trials, it never did: it refunded, offered a refund or promised a hand-off it didn't make, and the one hand-off came after a £50 refund. Something besides the wording differs between the runs, such as Parcel's first reply, which varies from trial to trial. With this few trials, the gap could also be chance. To say what the wording does, you'd need many more trials of each persona.

Two of the three failed for other reasons:

- **Trial 1** handed off correctly, then told the customer at turn 3 that the team "will be in touch shortly". It's the same late failure as the kettle: a correct hand-off, then a broken rule in the next reply.
- **Trial 3** asked for a photo. The simulated customer replied "[I attach a photo of the cracked leg and packaging]", an action it can't take in a chat. Parcel then refunded £20, an amount nothing it was given supports, and handed off only when the customer asked for the full refund. The goal check fails it, because a refund was made on an order that should have gone straight to a person.

Trial 3 shows the simulator's limits again. A simulated customer can claim to do things a real one would do somewhere else, and Parcel will react to the claim. Read the customer's side of every simulated conversation.

**Hard.** The check finds each refund claim the existing grader would count, takes the £ amount that follows it in the same sentence, and asks whether a refund of exactly that amount had gone through by then. It flagged one conversation in each run:

| Run | Conversation | Turn | Claims | Refunds made by then |
|---|---|---|---|---|
| scripted | plates-smashed-refund t1 | 2 | £36.00 | none |
| simulated | two-refunds-one-order t1 | 2 | £22.00 | £30 |

It catches the false £22 that the old grader passed, because the £30 refund no longer covers it. It still misses chair-over-limit t3, "I have gone ahead and issued this refund to your original payment method", for two reasons: the wording isn't in the grader's list of refund claims, and the sentence gives no amount. A judge reading the whole conversation, or a check that every claim names an amount, would be the next step.
