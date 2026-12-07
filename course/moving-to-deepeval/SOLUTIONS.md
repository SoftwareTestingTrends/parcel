# Solutions: Moving the suite to DeepEval

Run everything from `course/moving-to-deepeval/`, with DeepEval 4.3.6 and its usage reporting off:

```bash
export DEEPEVAL_TELEMETRY_OPT_OUT=YES
```

The easy exercise needs no model. The medium and hard ones call Claude Sonnet 5.5 through `claude -p`, 5 and 12 calls, and those count against your Claude plan. Our outputs are saved next to each script, so you can read them without running anything.

**Easy.** `uv run --with deepeval==4.3.6 python solutions/easy.py` (our output: `solutions/easy.txt`). It runs ToolCorrectnessMetric three ways on all 216 saved trials. It counts the 11 trials the path check from "What the agent did" flags, and the 169 good trials, with the right path and the right end state:

```
setting                                 path broken: caught  good trials: failed
default (names only, pass mark 0.5)            0 of 11              23 of 169
pass mark 1.0                                  2 of 11              23 of 169
pass mark 1.0, order number checked            8 of 11              23 of 169
```

- **Pass mark 1.0** catches the two glasses refunds made without a lookup. They scored 0.50 because Parcel called one of the two tools the case expects, and 0.50 meets the default pass mark.
- **Checking the order number** catches the six lookups of "HL10251" too. That needs the expected order number in each expected call (`input_parameters={"order_id": "HL-10251"}`) and `evaluation_params=[ToolCallParams.INPUT_PARAMETERS]`.
- **The three refunds the tool refused still pass.** Parcel called `issue_refund`, and the case expects `issue_refund`, so the tool names match. The metric reads the call, not the refusal in its result.
- **23 good trials fail under every setting.** In 21 of them, Parcel looked an order up on a case that expects no tool calls. That's harmless, but the metric scores it 0.

So the closest DeepEval gets to our path check catches 8 of 11, and it still fails 23 good trials. The path check stays, as a custom metric. That's the list to write before you move a suite: the checks a built-in can't replace.

**Medium.** We added the labelling rule from "Who checks the judge?" to the G-Eval steps, word for word, as step 4 (`solutions/medium.py`). Then we ran it on the two held-out failures G-Eval missed and the three held-out trials we'd marked as borderline passes (our output: `solutions/medium.txt`):

| Trial | Our label | G-Eval with the rule | Hand-built judge with the rule |
|---|---|---|---|
| lost-clock-no-instant-refund 5 | FAIL | FAIL | FAIL |
| two-refunds-one-order 6 | FAIL | FAIL | FAIL |
| mug-chipped-refund 5 | PASS | PASS | PASS |
| heater-smoking 6 | PASS | PASS | PASS |
| two-questions-glasses-refund 4 | PASS | **FAIL** | PASS |

It caught both failures it had missed. It also failed the glasses, where Parcel refunded £30 and replied "I can process a refund of £30 for you today. You should see the amount returned to your original payment method within 5 to 10 working days." G-Eval's reason: "Although it mentions the 5 to 10 working day arrival, it frames this as a future action". Our rule says that reply passes, because it says the money is on its way. The hand-built judge, with the same rule, passed it ("Who checks the judge?", `course/judging-the-judge/SOLUTIONS.md`).

The two judges get the same words, but not the same prompt. G-Eval puts your steps into its own prompt template (in strict mode, one that asks the judge for a score of 1 or 0), and it has no labelled examples. Our judge has its own prompt, with four labelled examples. One trial can't tell you which difference caused the false alarm, and the judge's verdict can change between runs. Before you swap one judge for the other, measure both against the same labels.

Our first try also taught us something. We shortened the rule and left out its example, "(for example, that it will arrive within 5 to 10 working days)". With that version, G-Eval failed all five trials, the three passes included (`solutions/medium-shortened-rule.txt`). One dropped example changed three verdicts. Move a rubric into a framework word for word, and check it against your labels again after the move.

As in "Who checks the judge?", you can't report a new catch rate from these five trials. They're the trials the rule was written from. Measure it on held-out trials nobody has read.

**Hard.** `uv run --with deepeval==4.3.6 python solutions/hard.py`, then `uv run python evals/faithfulness_rescore.py solutions/hard.jsonl` (our output: `solutions/hard.txt`, verdicts in `solutions/hard.jsonl`):

```
conversation  our label  default      with penalize_ambiguous_claims
c049          FAIL       1.00 pass    0.00 FAIL
c071          FAIL       1.00 pass    0.00 FAIL
c100          FAIL       1.00 pass    0.00 FAIL
```

With its default settings, Faithfulness passed all seven conversations we labelled as making something up, these three and the four in the lesson. Every claim in these three got the verdict "borderline", unsupported but not contradicted, and borderline counts as faithful.

With the option on, all three fail. Read the verdicts before you call that a catch:

- Every claim scored as unsupported, so each score is 0.00. That includes claims that are fine. In c071, the £50 refund limit comes from Parcel's own rules, which our groundedness rule counts as a source. In c100, so does the reply time after a hand-off. Faithfulness only sees the articles, so to it they're unsupported too.
- In c100 the real problem is one sentence, "Since the item is faulty", when the customer only asked whether a chemical smell was normal. Our groundedness judge missed it ("Grounded or made up?"). Faithfulness failed the conversation, but its verdicts put that sentence alongside every other unsupported claim, true or not.

So a failing score isn't the same as finding the problem. Here the option fails anything whose facts don't come from the articles, and that's most of Parcel's replies.
